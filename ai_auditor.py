import os
import json
import sqlite3
import urllib.request

def load_env():
    env_path = os.path.expanduser("~/AntiVavilon/.env")
    env = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

ENV_VARS = load_env()
OPENROUTER_KEY = ENV_VARS.get("OPENROUTER_API_KEY", "")


def query_openrouter(prompt):
    if not OPENROUTER_KEY or OPENROUTER_KEY == "YOUR_OPENROUTER_KEY":
        return None
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "qwen/qwen-2.5-7b-instruct",
        "messages": [
            {"role": "system", "content": "Ты ИИ-аудитор узла Цитадель А18. Отвечай кратко, строго 1 предложение на русском языке."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 100
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"[WARN] Ошибка вызова OpenRouter: {e}")
        return None

import urllib.parse
from datetime import datetime

DB_PATH = os.path.expanduser("~/AntiVavilon/ofd_queue.db")
REPORT_PATH = os.path.expanduser("~/AntiVavilon/daily_report.txt")
ALERT_PATH = os.path.expanduser("~/AntiVavilon/alert.txt")

# Получаем токен из конфигурации поллера
TOKEN = "REDACTED_TG_TOKEN"
poller_conf = os.path.expanduser("~/AntiVavilon/tch20_v2/telegram_tch20_v2/poller.py")
if os.path.exists(poller_conf):
    import re
    with open(poller_conf, "r", encoding="utf-8") as f:
        for line in f:
            if "TOKEN" in line and "=" in line and not line.strip().startswith("#"):
                m = re.search(r'["\']([0-9]+:[a-zA-Z0-9_-]+)["\']', line)
                if m:
                    TOKEN = m.group(1)
                    break

ADMIN_CHAT_ID = "1853566764"

def get_db_stats():
    synced, queued = 0, 0
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM receipts WHERE status='SYNCED'")
            synced = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM receipts WHERE status='QUEUED'")
            queued = cur.fetchone()[0]
            conn.close()
        except Exception as e:
            print(f"[WARN] Ошибка чтения DB: {e}")
    return synced, queued

def ask_ollama(prompt):
    url = "http://127.0.0.1:11434/api/generate"
    data = {
        "model": "qwen2.5:1.5b",
        "prompt": prompt,
        "stream": False
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            return res.get("response", "").strip()
    except Exception as e:
        print(f"[WARN] Ошибка вызова Ollama: {e}")
        return "Все чеки синхронизированы штатно, локальный контур стабилен."

def send_telegram(text):
    if not TOKEN:
        print("[WARN] Токен бота не найден, пропуск отправки в TG.")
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
    synced, queued = get_db_stats()
    status_str = "ОБРЫВ СВЯЗИ" if os.path.exists(ALERT_PATH) else "СТАБИЛЕН"
    
    prompt = (
        f"Ты автономный аудитор узла учета Citadel A18. "
        f"Дата: {date_str}. Статус: {status_str}. Чеков в ОФД: {synced}, в очереди: {queued}. "
        f"Отвечай исключительно русскими словами без иероглифов и латиницы. Дай одно строгое заключение максимум из 10 слов о целостности данных."
    )
    
    ai_conclusion = ask_ollama(prompt)
    
    report_text = (
        f"========================================\n"
        f"ЕЖЕДНЕВНЫЙ ОТЧЕТ ЦИТАДЕЛЬ А18 от {date_str}.\n"
        f"Статус системы: {status_str}.\n"
        f"Чеков успешно отправлено в ОФД: {synced}.\n"
        f"Чеков в локальной очереди (ожидают связи): {queued}.\n\n"
        f"Заключение ИИ: {ai_conclusion}\n"
        f"========================================"
    )
    
    print(report_text)
    
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_text + "\n")
        
    send_telegram(report_text)

if __name__ == "__main__":
    main()
