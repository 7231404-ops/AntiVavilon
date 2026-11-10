#!/usr/bin/env python3
import os
import re
import time
import sqlite3
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Получаем токен из .env или poller.py
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
if not BOT_TOKEN:
    for path in [os.path.expanduser("~/AntiVavilon/.env"), os.path.expanduser("~/AntiVavilon/tch20_v2/telegram_tch20_v2/poller.py")]:
        if os.path.exists(path):
            m = re.search(r'["\']?([0-9]{8,10}:[a-zA-Z0-9_-]{35})["\']?', open(path).read())
            if m:
                BOT_TOKEN = m.group(1)
                break

if not BOT_TOKEN:
    raise ValueError("TG_BOT_TOKEN не обнаружен.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Инициализация БД
conn = sqlite3.connect(os.path.expanduser("~/AntiVavilon/gatekeeper.db"))
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS access_log (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    status TEXT,
    request_time REAL,
    verified_time REAL
)
''')
conn.commit()

@dp.chat_join_request()
async def handle_join_request(update: types.ChatJoinRequest):
    user = update.from_user
    req_time = time.time()
    
    # 1. Первичный фильтр: проверка профиля
    if not user.username and (not user.last_name or len(user.first_name) < 2):
        await update.decline()
        cursor.execute("INSERT OR REPLACE INTO access_log VALUES (?, ?, ?, 'AUTO_REJECT_ANON', ?, 0)",
                       (user.id, user.username or "", user.first_name, req_time))
        conn.commit()
        return

    # 2. Ловушка и проверка через ЛС
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Узел связи Цитадель А18", callback_data=f"verify_ok:{update.chat.id}:{req_time}"),
            InlineKeyboardButton(text="Быстрый заработок / 18+", callback_data=f"verify_ban:{update.chat.id}:{req_time}")
        ]
    ])
    
    try:
        await bot.send_message(
            chat_id=user.id,
            text=(
                f"Приветствуем, {user.first_name}.\n"
                "Заявка на вход в чат получена.\n\n"
                "Подтвердите цель вступления:"
            ),
            reply_markup=kb
        )
        cursor.execute("INSERT OR REPLACE INTO access_log VALUES (?, ?, ?, 'PENDING', ?, 0)",
                       (user.id, user.username or "", user.first_name, req_time))
        conn.commit()
    except Exception:
        # Личка закрыта — бот не может валидировать
        await update.decline()

@dp.callback_query(F.data.startswith("verify_"))
async def process_verification(callback: types.CallbackQuery):
    action, chat_id, str_req_time = callback.data.split(":")
    chat_id = int(chat_id)
    req_time = float(str_req_time)
    response_delta = time.time() - req_time
    user_id = callback.from_user.id

    # 3. Тайм-гейт: отсев моментальных ботов (< 1.2 сек)
    if response_delta < 1.2:
        await callback.message.edit_text("Обнаружена машинная реакция (< 1.2 сек). Доступ запрещен.")
        await bot.decline_chat_join_request(chat_id=chat_id, user_id=user_id)
        cursor.execute("UPDATE access_log SET status = 'BOT_TIMING_BAN', verified_time = ? WHERE user_id = ?",
                       (time.time(), user_id))
        conn.commit()
        return

    if action == "verify_ok":
        await bot.approve_chat_join_request(chat_id=chat_id, user_id=user_id)
        await callback.message.edit_text("Доступ подтвержден. Добро пожаловать.")
        cursor.execute("UPDATE access_log SET status = 'APPROVED', verified_time = ? WHERE user_id = ?",
                       (time.time(), user_id))
        conn.commit()
    else:
        # Ловушка
        await bot.decline_chat_join_request(chat_id=chat_id, user_id=user_id)
        await callback.message.edit_text("Отказ. Нарушение правил.")
        cursor.execute("UPDATE access_log SET status = 'HONEYPOT_BAN', verified_time = ? WHERE user_id = ?",
                       (time.time(), user_id))
        conn.commit()

async def main():
    print("[*] Фильтр Цитадели запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
