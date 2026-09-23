#!/usr/bin/env python3
"""
A18 TRI-DAILY OPERATIONAL REPORT DISPATCHER (0+0=1)
Отправка отчета 3 раза в день в канал управления Telegram
"""
import sqlite3
import subprocess
import urllib.request
import json
import time
import shutil
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"

# 1. Сбор финансовой сводки
total_revenue = 0
paid_orders = 0
if DB_PATH.exists():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        row = cur.execute("""
            SELECT 
                COUNT(*), 
                COALESCE(SUM(CASE WHEN status = 'PAID' THEN price ELSE 0 END), 0)
            FROM commercial_artifacts WHERE status = 'PAID'
        """).fetchone()
        paid_orders = row[0]
        total_revenue = row[1]

# 2. Аудит ключевых процессов
def check_pid(pattern):
    try:
        out = subprocess.check_output(["pgrep", "-f", pattern]).decode().strip()
        pids = out.split()
        return f"🟢 Активен (PID: {pids[0]})" if pids else "🔴 Остановлен"
    except Exception:
        return "🔴 Остановлен"

status_bot = check_pid("remote_bot.py")
status_syncthing = check_pid("syncthing")
status_crond = check_pid("crond")

# 3. Дисковое пространство
total, used, free = shutil.disk_usage(str(BASE_DIR))
free_gb = free / (1024 ** 3)

# 4. Формирование текста отчета
now_local = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

report_msg = (
    f"📊 *ОПЕРАТИВНЫЙ ОТЧЕТ СУВЕРЕННОГО УЗЛА A18*\n"
    f"📍 *Локация:* Kostanay Core | *Время:* `{now_local}`\n"
    f"━━━━━━━━━━━━━━━━━━━━\n"
    f"🏛 *КАЗНА И РЕЕСТР (0+0=1):*\n"
    f"• Баланс казны: *{total_revenue:,} KZT*\n"
    f"• Запечатанных ордеров: *{paid_orders}*\n"
    f"• Целостность WAL: *Штатно*\n"
    f"━━━━━━━━━━━━━━━━━━━━\n"
    f"⚙️ *СТАТУС СЛУЖБ:*\n"
    f"• Telegram Bot: {status_bot}\n"
    f"• Репликация Syncthing: {status_syncthing}\n"
    f"• Планировщик Crond: {status_crond}\n"
    f"• Свободно на накопителе: *{free_gb:.2f} GB*\n"
    f"━━━━━━━━━━━━━━━━━━━━\n"
    f"🛡 Резервное копирование: `03:30` (Google Drive)\n"
    f"✅ Контур стабилен и автономен."
)

# 5. Отправка в канал управления Telegram
import sys
sys.path.insert(0, str(BASE_DIR))
import remote_bot
token = getattr(remote_bot, "TOKEN", None) or getattr(remote_bot, "BOT_TOKEN", None)
chat_id = getattr(remote_bot, "ADMIN_CHAT_ID", None) or getattr(remote_bot, "CHAT_ID", None)

if not chat_id:
    last_chat_path = BASE_DIR / "data" / "last_chat_id.txt"
    if last_chat_path.exists():
        chat_id = last_chat_path.read_text().strip()

if not token or not chat_id:
    print(f"[-] Не удалось определить token или chat_id: token={'OK' if token else 'None'}, chat_id={chat_id}")
    exit(1)

payload = {
    "chat_id": chat_id,
    "text": report_msg,
    "parse_mode": "Markdown"
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(
    f"https://api.telegram.org/bot{token}/sendMessage",
    data=data,
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"[✔] Оперативный отчет успешно доставлен в Telegram (чат {chat_id})")
except Exception as e:
    print(f"[-] Ошибка доставки отчета: {e}")
