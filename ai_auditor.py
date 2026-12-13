#!/usr/bin/env python3
import os
import json
import re
import sqlite3
import urllib.request
import urllib.parse
from datetime import datetime

HOME = os.path.expanduser("~")
DB_PATH = os.path.join(HOME, "AntiVavilon/ofd_queue.db")
REPORT_PATH = os.path.join(HOME, "AntiVavilon/daily_report.txt")
ALERT_PATH = os.path.join(HOME, "AntiVavilon/alert.txt")
LOCAL_GW = "http://127.0.0.1:9007/v1/chat/completions"

HARD_TRUTH_AUDITOR_SYS = (
    "ИНВАРИАНТ A18 HARD-TRUTH: Ты бескомпромиссный аудитор узла Citadel A18. "
    "Запрещено приукрашивать состояние системы. Отвечай строго на русском языке, "
    "без иероглифов, латиницы (кроме ОФД), символов валют ($/USD/KZT) и выдуманных сущностей. "
    "Переданные числа — это количество фискальных чеков в штуках (шт.), а не деньги и не пользователи. "
    "Сформулируй 1 короткое предложение (до 12 слов) строго по переданным фактам."
)

def load_env_multi():
    env = {}
    for fname in (".env", ".control_channel.env"):
        p = os.path.join(HOME, "AntiVavilon", fname)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    s = line.strip()
                    if s and not s.startswith("#") and "=" in s:
                        k, v = s.split("=", 1)
                        val = v.strip().strip('"').strip("'")
                        if val:
                            env[k.strip()] = val
    return env

ENV_VARS = load_env_multi()
OPENROUTER_KEY = ENV_VARS.get("OPENROUTER_API_KEY", "")
TOKEN = ENV_VARS.get("TELEGRAM_BOT_TOKEN", "")
ADMIN_CHAT_ID = ENV_VARS.get("ALLOWED_CHAT_ID") or ENV_VARS.get("ADMIN_CHAT_ID") or "1853566764"

def get_db_stats():
    if not os.path.exists(DB_PATH):
        return None, None, "БД ofd_queue.db не найдена"
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT count(*) FROM receipts WHERE status='SYNCED'")
        synced = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM receipts WHERE status='QUEUED'")
        queued = cur.fetchone()[0]
        conn.close()
        return synced, queued, None
    except Exception as e:
        return None, None, f"Ошибка чтения БД: {e}"

def sanitize_hard_truth(ans: str, synced: int, queued: int, db_err: str) -> str:
    if db_err:
        return f"СБОЙ АУДИТА: {db_err}."
    bad_pattern = re.compile(r"(\$\s*\d+|\bODF\b|\bUSD\b|\bKZT\b|доллар|сумм|пользовател|тенге)", re.IGNORECASE)
    if not ans or bad_pattern.search(ans):
        if queued and queued > 0:
            return f"ТРЕВОГА: В очереди ОФД ожидает {queued} шт. чеков (отправлено {synced} шт.)."
        return f"Состояние системы Citadel A18 стабильно: в ОФД отправлено {synced} шт., в очереди {queued} шт."
    return ans

def ask_sovereign_gateway(prompt: str, db_err: str, synced: int, queued: int):
    # 1. Если есть OPENROUTER_API_KEY — пробуем внешний контур
    if OPENROUTER_KEY and OPENROUTER_KEY not in ("none", "YOUR_OPENROUTER_KEY"):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps({
                    "model": "qwen/qwen-2.5-7b-instruct",
                    "messages": [
                        {"role": "system", "content": HARD_TRUTH_AUDITOR_SYS},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 80
                }).encode("utf-8"),
                headers={"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return sanitize_hard_truth(data["choices"][0]["message"]["content"].strip(), synced, queued, db_err)
        except Exception as e:
            print(f"[WARN] OpenRouter недоступен: {e}")

    # 2. Основной автономный контур: локальный шлюз A18 (127.0.0.1:9007)
    try:
        req = urllib.request.Request(
            LOCAL_GW,
            data=json.dumps({
                "model": "a18-sovereign-qwen2.5-0.5b",
                "messages": [
                    {"role": "system", "content": HARD_TRUTH_AUDITOR_SYS},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 60
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            ans = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            if ans:
                return sanitize_hard_truth(ans, synced, queued, db_err)
    except Exception as e:
        print(f"[WARN] Шлюз 9007 недоступен: {e}")

    # 3. Hard-Truth детерминированный фолбэк (никаких ложных "всё стабильно")
    if db_err:
        return f"СБОЙ АУДИТА: {db_err}; ИИ-шлюз 9007 не ответил."
    if queued and queued > 0:
        return f"ТРЕВОГА: В очереди ОФД зависло {queued} чеков; ИИ-шлюз 9007 недоступен."
    return "ДАННЫХ НЕДОСТАТОЧНО: ИИ-шлюз 9007 недоступен, автоматическая верификация не выполнена."

def send_telegram(text: str):
    if not TOKEN:
        print("[WARN] TELEGRAM_BOT_TOKEN не найден в .env/.control_channel.env, пропуск отправки.")
        return
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": ADMIN_CHAT_ID,
        "text": text
    }).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                print("[OK] Отчет доставлен администратору в Telegram.")
    except Exception as e:
        print(f"[FAIL] Ошибка отправки в Telegram: {e}")

def main():
    date_str = datetime.now().strftime("%d.%m.%Y")
    synced, queued, db_err = get_db_stats()

    if db_err:
        status_str = f"ОШИБКА БД ({db_err})"
        synced_disp, queued_disp = "Н/Д", "Н/Д"
    elif os.path.exists(ALERT_PATH):
        status_str = "ОБРЫВ СВЯЗИ (ALERT)"
        synced_disp, queued_disp = synced, queued
    elif queued > 0:
        status_str = f"ОЧЕРЕДЬ ОФД ({queued} НЕ ОТПРАВЛЕНО)"
        synced_disp, queued_disp = synced, queued
    else:
        status_str = "СТАБИЛЕН"
        synced_disp, queued_disp = synced, queued

    prompt = (
        f"Дата: {date_str}. Статус: {status_str}. Отправлено чеков в ОФД: {synced_disp} шт., "
        f"чеков в очереди: {queued_disp} шт. (это количество чеков в штуках, не деньги). "
        f"Сформулируй одно строгое заключение о целостности данных."
    )

    ai_conclusion = ask_sovereign_gateway(prompt, db_err, synced or 0, queued or 0)

    report_text = (
        f"========================================\n"
        f"ЕЖЕДНЕВНЫЙ ОТЧЕТ ЦИТАДЕЛЬ А18 от {date_str}.\n"
        f"Статус системы: {status_str}.\n"
        f"Чеков успешно отправлено в ОФД: {synced_disp}.\n"
        f"Чеков в локальной очереди (ожидают связи): {queued_disp}.\n\n"
        f"Заключение ИИ (Hard-Truth): {ai_conclusion}\n"
        f"========================================"
    )

    print(report_text)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_text + "\n")

    send_telegram(report_text)

if __name__ == "__main__":
    main()
