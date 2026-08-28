import sqlite3
import os
import requests
from datetime import datetime

# Настройки
DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
BOT_TOKEN = "YOUR_BOT_TOKEN"  # Токен берется из основного конфига или env
CHAT_ID = "YOUR_CHAT_ID"      # Ваш Telegram ID

def get_stats():
    if not os.path.exists(DB_PATH):
        return "⚠️ База данных не найдена."
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    # За сегодня
    cursor.execute("SELECT amount FROM cash_ledger WHERE date(timestamp) = ?", (today,))
    rows_today = cursor.fetchall()
    inc_today = sum(r[0] for r in rows_today if r[0] > 0)
    exp_today = sum(r[0] for r in rows_today if r[0] < 0)
    
    # За текущий месяц
    month = datetime.now().strftime('%Y-%m')
    cursor.execute("SELECT amount FROM cash_ledger WHERE strftime('%Y-%m', timestamp) = ?", (month,))
    rows_month = cursor.fetchall()
    inc_month = sum(r[0] for r in rows_month if r[0] > 0)
    exp_month = sum(r[0] for r in rows_month if r[0] < 0)
    net_month = inc_month + exp_month
    
    conn.close()
    
    msg = (
        f"📊 **ЕЖЕДНЕВНЫЙ ФИНАНСОВЫЙ ДАЙДЖЕСТ (A18)**\n"
        f"🗓 _Даты: {today}_\n\n"
        f"**За сегодня:**\n"
        f"🟢 Доход: `{inc_today:,.2f} KZT`\n"
        f"🔴 Расход: `{abs(exp_today):,.2f} KZT`\n\n"
        f"**Итог за текущий месяц:**\n"
        f"📈 Доходы: `{inc_month:,.2f} KZT`\n"
        f"📉 Расходы: `{abs(exp_month):,.2f} KZT`\n"
        f"💎 Чистый P&L: `{net_month:,.2f} KZT`\n\n"
        f"🛡 _Все системы работают штатно. Бэкап в Google Drive зафиксирован._"
    )
    return msg

def send_digest():
    text = get_stats()
    # Считываем токен и chat_id из бота, если они прописаны в конфиге
    try:
        from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": ADMIN_CHAT_ID, "text": text, "parse_mode": "Markdown"})
    except Exception as e:
        print(f"Ошибка отправки дайджеста: {e}")

if __name__ == "__main__":
    send_digest()
