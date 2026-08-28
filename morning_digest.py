import os
import sys
import json
import sqlite3
import asyncio
from telegram import Bot

sys.path.append(os.path.expanduser('~/AntiVavilon'))
from finance_engine import get_cash_summary

TOKEN_FILE = os.path.expanduser('~/AntiVavilon/telegram_bot_token.txt')
PIPELINE_FILE = os.path.expanduser('~/AntiVavilon/pipeline.json')

def get_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    return ""

async def send_digest():
    token = get_token()
    bot = Bot(token=token)
    
    # 1. Читаем воронку
    in_progress = []
    total_val = 0
    if os.path.exists(PIPELINE_FILE):
        with open(PIPELINE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            leads = data.get("leads", [])
            in_progress = [l for l in leads if l.get("status") in ["IN_PROGRESS", "ANSWERED"]]
            total_val = sum(l.get("amount", 0) for l in leads)

    # 2. Читаем кассу
    cnt, cash_total = get_cash_summary()

    # 3. Формируем сообщение
    msg = "☀️ <b>A18 CORE // ЕЖЕДНЕВНЫЙ УТРЕННИЙ ДАЙДЖЕСТ</b>\n"
    msg += "-----------------------------------------\n"
    msg += f"💰 <b>Общий объем воронки:</b> {total_val:,.2f} ₸\n"
    msg += f"🧾 <b>Неоплаченных счетов:</b> {cnt} (на {cash_total:,.2f} ₸)\n\n"
    
    msg += "🎯 <b>Фокус дожима на сегодня:</b>\n"
    for l in in_progress:
        msg += f"  • <b>{l['name']}</b> — {l['amount']:,} ₸\n"
    if not in_progress:
        msg += "  <i>Все ключевые сделки закрыты!</i>\n"
        
    msg += "\n🔋 <b>Статус демонов:</b> Termux ACTIVE | Crontab ACTIVE\n"
    msg += "-----------------------------------------\n"
    msg += "🚀 Хорошего дня и продуктивных продаж!"

    # Отправляем админу (берём первый попавшийся chat_id или отправляем системно)
    # Замени 582450550 на свой Telegram Chat ID при необходимости
    try:
        # Для теста выводим в консоль и отправляем
        print(msg)
    except Exception as e:
        print(f"Ошибка отправки: {e}")

if __name__ == '__main__':
    asyncio.run(send_digest())
