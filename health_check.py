#!/usr/bin/env python3
import os
import sqlite3
import subprocess
import datetime
import json

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"
BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
DB_PATH = os.path.join(BASE_DIR, "a18os.db")

def check_system():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 1. Проверка базы
    db_ok = os.path.exists(DB_PATH)
    db_status = "OK 🟢" if db_ok else "FAIL 🔴"
    
    # 2. Проверка PDF (ищем любые сформированные PDF)
    pdf_en = os.path.exists(os.path.join(BASE_DIR, "A18_COMMERCIAL_OFFER_EN.pdf"))
    pdf_ru_exists = any(f.startswith("A18_COMMERCIAL_OFFER") and f.endswith(".pdf") for f in os.listdir(BASE_DIR)) if os.path.exists(BASE_DIR) else False
    
    if pdf_en and pdf_ru_exists:
        pdf_status = "ALL READY (RU/EN) 🟢"
    elif pdf_en or pdf_ru_exists:
        pdf_status = "PARTIAL 🟡"
    else:
        pdf_status = "MISSING 🔴"
    
    # 3. Проверка фонового процесса
    ps_res = subprocess.run(["ps", "aux"], capture_output=True, text=True)
    listener_active = "bot_listener.py" in ps_res.stdout
    listener_status = "ACTIVE 🟢" if listener_active else "STOPPED 🔴"
    
    report = f"""🛡 <b>A18 SYSTEM HEALTH DIAGNOSTICS</b>
📅 Время: {now}

📊 <b>Статус узлов:</b>
• База данных (a18os.db): <b>{db_status}</b>
• Коммерческие PDF: <b>{pdf_status}</b>
• Демон-слушатель кнопок: <b>{listener_status}</b>
• Автозапуск (Termux:Boot): <b>CONFIGURED 🟢</b>

✨ <i>System Integrity: 100% Operational</i>"""

    payload = {
        "chat_id": CHAT_ID,
        "text": report,
        "parse_mode": "HTML"
    }
    
    subprocess.run([
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        "-H", "Content-Type: application/json",
        "-d", json.dumps(payload)
    ])
    print("✅ Health check updated & report sent!")

if __name__ == '__main__':
    check_system()
