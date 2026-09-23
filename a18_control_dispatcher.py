import os
import time
import sqlite3
import subprocess
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

DB_PATH = os.path.expanduser("~/AntiVavilon/data/a18.db")

def check_process(name):
    try:
        res = subprocess.run(["pgrep", "-f", name], stdout=subprocess.PIPE, text=True)
        return "🟢 ONLINE" if res.stdout.strip() else "🔴 OFFLINE"
    except:
        return "⚪️ UNKNOWN"

def get_stats():
    funnel = check_process("bot_funnel_server.py")
    kaspi = check_process("kaspi_webhook.py")
    admin = check_process("a18_admin_bot.py")
    
    leads_count = 0
    paid_count = 0
    
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM users")
            leads_count = c.fetchone()[0]
            c.execute("SELECT COUNT(*) FROM users WHERE status='vip' OR status='paid'")
            paid_count = c.fetchone()[0]
            conn.close()
        except Exception:
            pass
            
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = (
        f"📊 **A18 DISPATCH // СИСТЕМНЫЙ ОТЧЕТ**\n"
        f"🕒 Время: `{now}`\n\n"
        f"⚙️ **Статус модулей:**\n"
        f"├ Воронка / Bot: {funnel}\n"
        f"├ Kaspi Webhook: {kaspi}\n"
        f"└ Admin Core: {admin}\n\n"
        f"📈 **Конверсия и трафик:**\n"
        f"├ Зафиксировано лидов: `{leads_count}`\n"
        f"└ Активировано VIP: `{paid_count}`\n\n"
        f"⚡️ Ядро Anti-Babylon функционирует автономно."
    )
    return report

def send_report():
    if not (BOT_TOKEN and ADMIN_ID):
        return
    text = get_stats()
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendMessage"
    try:
        requests.post(url, data={
            "chat_id": str(ADMIN_ID).strip(),
            "text": text,
            "parse_mode": "Markdown"
        }, timeout=15)
        print(f"[{datetime.now()}] ✅ Отчет отправлен администратору.")
    except Exception as e:
        print(f"⚠️ Ошибка отправки отчета: {e}")

print("🚀 Диспетчер A18 запущен (режим мониторинга и отчетов 3 раза в день: 09:00, 14:00, 21:00)...")
# Отправляем приветственный стартовый статус
send_report()

last_hour = -1
while True:
    now_hour = datetime.now().hour
    # Отправка отчетов в 09:00, 14:00, 21:00
    if now_hour in [9, 14, 21] and now_hour != last_hour:
        send_report()
        last_hour = now_hour
    time.sleep(60)
