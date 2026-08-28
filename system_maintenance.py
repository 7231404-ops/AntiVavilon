import os
import sys
import sqlite3
import json
import asyncio
from datetime import datetime, timedelta
from telegram import Bot

BASE_DIR = os.path.expanduser('~/AntiVavilon')
TOKEN_FILE = os.path.join(BASE_DIR, 'telegram_bot_token.txt')
CHAT_FILE = os.path.join(BASE_DIR, 'data/last_chat_id.txt')
DB_PATH = os.path.join(BASE_DIR, 'data/finance.db')
PIPELINE_FILE = os.path.join(BASE_DIR, 'pipeline.json')

def get_credentials():
    token = open(TOKEN_FILE).read().strip() if os.path.exists(TOKEN_FILE) else None
    chat_id = open(CHAT_FILE).read().strip() if os.path.exists(CHAT_FILE) else None
    return token, chat_id

async def send_daily_digest():
    """Сбор и отправка дневной финансовой аналитики"""
    token, chat_id = get_credentials()
    if not token or not chat_id:
        return

    today_str = datetime.now().strftime("%Y-%m-%d")
    total_income = 0.0
    today_count = 0

    # 1. Считаем поступления из БД
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT amount FROM transactions WHERE doc_type='PAYMENT_IN'")
            rows = cur.fetchall()
            today_count = len(rows)
            total_income = sum(r[0] for r in rows if r[0])
            conn.close()
        except Exception as e:
            print(f"⚠️ Ошибка БД: {e}")

    # 2. Анализ воронки
    paid_leads = 0
    in_progress = 0
    if os.path.exists(PIPELINE_FILE):
        try:
            with open(PIPELINE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            leads = data.get('leads', [])
            paid_leads = len([l for l in leads if l.get('status') == 'PAID'])
            in_progress = len([l for l in leads if l.get('status') != 'PAID'])
        except Exception as e:
            print(f"⚠️ Ошибка воронки: {e}")

    caption = (
        f"📊 <b>ЕЖЕДНЕВНЫЙ ФИНАНСОВЫЙ ДАЙДЖЕСТ</b>\n"
        f"🗓 <i>{datetime.now().strftime('%d.%m.%Y')}</i>\n\n"
        f"💰 <b>Выручка (всего):</b> {total_income:,.2f} ₸\n"
        f"📑 <b>Транзакций проведено:</b> {today_count}\n\n"
        f"📈 <b>Состояние воронки:</b>\n"
        f"  ├ ✅ Оплачено: <b>{paid_leads}</b>\n"
        f"  └ ⏳ В работе: <b>{in_progress}</b>\n\n"
        f"⚙️ <i>Система A18 Core функционирует штатно.</i>"
    )

    bot = Bot(token=token)
    await bot.send_message(chat_id=chat_id, text=caption, parse_mode="HTML")
    print("✅ [DIGEST] Отчёт отправлен в Telegram.")

def cleanup_old_files(days=7):
    """Очистка старых PDF/MP3 и обрезка логов"""
    now = datetime.now()
    cutoff = now - timedelta(days=days)
    cleaned_count = 0

    # Очистка docs
    docs_dir = os.path.join(BASE_DIR, 'docs')
    if os.path.exists(docs_dir):
        for f in os.listdir(docs_dir):
            file_path = os.path.join(docs_dir, f)
            if os.path.isfile(file_path):
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                if file_time < cutoff:
                    os.remove(file_path)
                    cleaned_count += 1

    # Ротация логов (если > 5MB)
    logs_dir = os.path.join(BASE_DIR, 'data')
    for log_file in ['bot.log', 'webhook.log', 'guard.log']:
        log_path = os.path.join(logs_dir, log_file)
        if os.path.exists(log_path) and os.path.getsize(log_path) > 5 * 1024 * 1024:
            with open(log_path, 'w') as f:
                f.write(f"--- Log rotated at {now} ---\n")

    print(f"🧹 [CLEANUP] Удалено старых файлов: {cleaned_count}. Логи проверены.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--digest":
        asyncio.run(send_daily_digest())
    elif len(sys.argv) > 1 and sys.argv[1] == "--cleanup":
        cleanup_old_files()
    else:
        asyncio.run(send_daily_digest())
        cleanup_old_files()
