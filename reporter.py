import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path.home() / ".env")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

import sqlite3
import os
import subprocess
import requests

TOKEN = "***REMOVED_A18_OLD_1***"
ADMIN_CHAT_ID = 5129658514
DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")

def get_metrics():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(amount_usd), 0), COALESCE(SUM(amount_kzt), 0) FROM invoices WHERE status = 'PAID'")
        paid_cnt, total_usd, total_kzt = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM invoices WHERE status = 'PENDING'")
        pending_cnt = cur.fetchone()[0]
        conn.close()
        return paid_cnt, pending_cnt, total_usd, total_kzt
    except Exception as e:
        return 0, 0, 0.0, 0

def check_process(name):
    res = subprocess.run(f"pgrep -f '{name}'", shell=True, capture_output=True, text=True)
    return "🟢 ONLINE" if res.returncode == 0 else "🔴 DOWN"

paid, pending, usd, kzt = get_metrics()
bot_status = check_process("remote_bot.py")
cf_status = check_process("cloudflared")
dark_status = check_process("darkhttpd")

report = (
    "📊 *РЕГУЛЯРНЫЙ КОНТРОЛЬНЫЙ ОТЧЁТ: АНТИВАВИЛОН v5.1*\n\n"
    f"🤖 Remote Bot: {bot_status}\n"
    f"🌐 Cloudflare: {cf_status}\n"
    f"⚡ Darkhttpd: {dark_status}\n\n"
    f"💰 *Оплачено ордеров:* `{paid}`\n"
    f"⏳ *Ожидают оплаты:* `{pending}`\n"
    f"💵 *Касса USD:* `${usd:.2f}`\n"
    f"💳 *Касса KZT:* `{kzt:,.0f} ₸`\n\n"
    "🛡️ _Служба мониторинга активна. Следующий отчёт по расписанию._"
)

try:
    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={"chat_id": ADMIN_CHAT_ID, "text": report, "parse_mode": "Markdown"},
        timeout=15
    )
except Exception as e:
    print(f"Error sending report: {e}")
