#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import json
import sqlite3
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
EVIDENCE_FILE = BASE_DIR / "evidence_report.json"
LEDGER_DB = BASE_DIR / "tch20_v2" / "data" / "tch20_ledger.db"
ENV_FILE = BASE_DIR / ".control_channel.env"

def fmt_money(val: float) -> str:
    try:
        return f"{float(val):,.2f}".replace(",", " ")
    except Exception:
        return str(val)

def clean_val(v: str) -> str:
    return v.strip().strip('"').strip("'").strip()

def get_env_credentials():
    token = None
    chat_id = None
    if ENV_FILE.exists():
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    k = k.strip()
                    if k in ("A18_BOT_TOKEN", "SALES_BOT_TOKEN", "TELEGRAM_BOT_TOKEN"):
                        token = clean_val(v)
                    elif k in ("A18_CONTROL_CHAT_ID", "CONTROL_CHAT_ID", "TELEGRAM_CHAT_ID"):
                        chat_id = clean_val(v)

    if not token:
        token = clean_val(os.environ.get("SALES_BOT_TOKEN") or os.environ.get("A18_BOT_TOKEN") or "")
    if not chat_id:
        chat_id = clean_val(os.environ.get("CONTROL_CHAT_ID") or os.environ.get("A18_CONTROL_CHAT_ID") or "")

    return token, chat_id

def get_ledger_stats():
    if not LEDGER_DB.exists():
        return 0, 0.0, 0.0
    try:
        conn = sqlite3.connect(str(LEDGER_DB))
        cursor = conn.cursor()
        query = """
            SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0.0)
            FROM orders
            WHERE order_id NOT LIKE 'ORD-NEG-%'
              AND order_id NOT LIKE 'ORD-INGRESS-%'
              AND order_id NOT LIKE 'TEST-%'
        """
        cursor.execute(query)
        cnt, total = cursor.fetchone()
        conn.close()
        return cnt, total, total * 0.15
    except Exception as e:
        print(f"[!] Ошибка ledger: {e}", file=sys.stderr)
        return 0, 0.0, 0.0

def get_evidence_status():
    latest_hash = "N/A"
    facts_count = 0
    if EVIDENCE_FILE.exists():
        try:
            with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                facts_count = len(data.get("facts", []))
                latest_hash = data.get("integrity", {}).get("latest_hash", "N/A")
                if latest_hash == "N/A" and facts_count:
                    latest_hash = data["facts"][-1].get("hash", "N/A")
        except Exception as e:
            print(f"[!] Ошибка evidence: {e}", file=sys.stderr)
    return facts_count, latest_hash

def check_process(name_part: str) -> bool:
    try:
        res = subprocess.run(["pgrep", "-f", name_part], capture_output=True, text=True)
        return bool(res.stdout.strip())
    except Exception:
        return False

def ensure_poller_alive() -> str:
    proc_pattern = "telegram_tch20_v2/poller.py"
    if check_process(proc_pattern):
        return "🟢 В СТРОЮ"
    
    # Автоматический перезапуск упавшей службы
    poller_script = BASE_DIR / "tch20_v2/telegram_tch20_v2/poller.py"
    log_file = BASE_DIR / "storage/sales_poller.log"
    if poller_script.exists():
        with open(log_file, "a") as out:
            subprocess.Popen([sys.executable, str(poller_script)], stdout=out, stderr=out, start_new_session=True)
        return "🟡 ВОССТАНОВЛЕН (Auto-Heal)"
    return "🔴 НЕ НАЙДЕН"

def get_disk_info():
    total, used, free = shutil.disk_usage(str(Path.home()))
    free_gb = free // (2**30)
    total_gb = total // (2**30)
    return free_gb, total_gb

def build_report():
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    cnt, total, kazna = get_ledger_stats()
    facts_cnt, root_hash = get_evidence_status()
    free_gb, total_gb = get_disk_info()
    poller_status = ensure_poller_alive()

    hash_short = f"{root_hash[:16]}..." if len(root_hash) >= 16 else root_hash

    text = (
        f"⚡️ <b>ПУЛЬС УЗЛА CITADEL A18 | ТЧ-20</b>\n"
        f"<i>Метка времени: {now_str} (Костанай)</i>\n\n"
        f"🛡 <b>Боевые службы:</b>\n"
        f"• Sales Poller: <b>{poller_status}</b>\n"
        f"• Цепь SHA-256: <code>{hash_short}</code>\n"
        f"• Реестр инцидентов: <b>{facts_cnt} EV</b>\n\n"
        f"💰 <b>Финансовый контур:</b>\n"
        f"• Боевых контрактов: <b>{cnt}</b>\n"
        f"• Оборот: <b>{fmt_money(total)} KZT</b>\n"
        f"• Фонд Казны (15%): <b>{fmt_money(kazna)} KZT</b>\n\n"
        f"💾 <b>Хранилище среды:</b>\n"
        f"• Свободно: <b>{free_gb} ГБ</b> из {total_gb} ГБ\n\n"
        f"Статус: <i>Контур автономен. Сторожевой таймер активен.</i>"
    )
    return text

def send_telegram(text: str):
    token, chat_id = get_env_credentials()
    if not token or not chat_id:
        print("[!] Токен или Chat ID не заданы. Вывод:\n", text)
        return False

    import urllib.request
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print("[+] Рапорт успешно доставлен в Telegram.")
            return True
    except Exception as e:
        print(f"[!] Сбой отправки в Telegram: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    rep = build_report()
    send_telegram(rep)
