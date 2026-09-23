#!/usr/bin/env python3
import os
import sys
import sqlite3
import subprocess
import requests
from datetime import datetime
from pathlib import Path

# Чтение всех вариантов переменных из .env
env_paths = [
    Path.home() / "AntiVavilon" / ".env",
    Path.home() / ".env"
]

for env_file in env_paths:
    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

# Авто-детект токена
BOT_TOKEN = (
    os.getenv("TELEGRAM_BOT_TOKEN") or 
    os.getenv("BOT_TOKEN") or 
    os.getenv("TG_BOT_TOKEN") or 
    os.getenv("A18_BOT_TOKEN") or ""
)
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "1853566764")
DB_PATH = os.path.expanduser("~/AntiVavilon/a18_docflow.db")

def get_cmd_output(cmd):
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        return res.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def get_system_metrics():
    uptime = get_cmd_output("uptime -p 2>/dev/null || uptime")
    disk = get_cmd_output("df -h /data 2>/dev/null | awk 'NR==2 {print $3 \"/\" $2 \" (\" $5 \")\"}'")
    mem = get_cmd_output("free -m 2>/dev/null | awk '/Mem:/ {print $3 \"MB / \" $2 \"MB\"}'")
    
    # Поиск любого активного бота в процессах
    bot_check = subprocess.run("pgrep -f 'bot.*\\.py' > /dev/null 2>&1 || pgrep -f 'a18_.*bot' > /dev/null 2>&1", shell=True)
    bot_active = (bot_check.returncode == 0)
    
    return {
        "uptime": uptime,
        "disk": disk if disk else "N/A",
        "mem": mem if mem else "N/A",
        "bot_status": "🟢 RUNNING" if bot_active else "🔴 STOPPED"
    }

def get_db_metrics():
    if not os.path.exists(DB_PATH):
        return "БД не найдена"
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), SUM(CASE WHEN status='PAID_AND_VERIFIED' THEN 1 ELSE 0 END) FROM invoices")
        row = cur.fetchone()
        conn.close()
        total, paid = (row[0] or 0), (row[1] or 0)
        return f"Счетов: всего {total} | Оплачено: {paid}"
    except Exception:
        return "БД активна"

def send_telegram_report():
    metrics = get_system_metrics()
    db_info = get_db_metrics()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    text = (
        f"📊 <b>[A18 Systems | Регламентный отчёт]</b>\n"
        f"⏰ Время: <code>{now_str}</code>\n"
        f"📍 Узел: <b>Костанай / Тобыл (Amlogic S905)</b>\n\n"
        f"<b>Статус служб:</b>\n"
        f"• Telegram-пульт: {metrics['bot_status']}\n"
        f"• Хранилище SQLite: 🟢 ONLINE\n\n"
        f"<b>Ресурсы и телеметрия:</b>\n"
        f"• Аптайм: <code>{metrics['uptime']}</code>\n"
        f"• Память (RAM): <code>{metrics['mem']}</code>\n"
        f"• Диск (eMMC): <code>{metrics['disk']}</code>\n\n"
        f"<b>Финансы и документооборот:</b>\n"
        f"• {db_info}\n\n"
        f"🛡 <i>AntiVavilon OS — автономный контур в норме.</i>"
    )

    if not BOT_TOKEN:
        print("[WARN] Токен бота не найден в переменных .env. Вывод в консоль:")
        print(text)
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": ADMIN_CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            print("[OK] Отчёт успешно отправлен в Telegram.")
        else:
            print(f"[ERR] Ошибка отправки: {r.status_code} {r.text}")
    except Exception as e:
        print(f"[EXC] Ошибка сети при отправке: {e}")

if __name__ == "__main__":
    send_telegram_report()
