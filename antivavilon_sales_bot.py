#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import sqlite3
import random
import time
import requests
from pathlib import Path
from datetime import datetime

# Конфигурация
BOT_TOKEN = "REDACTED_TG_TOKEN"
ADMIN_CHAT_ID = 1853566764
DB_FILE = Path.home() / "AntiVavilon/data/antivavilon.db"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Ваши реквизиты для покупателей (замените на реальные при необходимости)
PAYMENT_DETAILS = (
    "💳 **РЕКВИЗИТЫ ДЛЯ ОПЛАТЫ:**\n\n"
    "• **Kaspi / Казахстан:** `+7 700 000 00 00` (2 500 ₸)\n"
    "• **Карта РФ / СБП:** `+7 900 000 00 00` (490 ₽)\n"
    "• **USDT (TON / TRC20):** по запросу\n\n"
    "📌 В комментарии к переводу укажите ваш номер заказа!"
)

# Ссылка или файл товара после оплаты
PRODUCT_PAYLOAD_TEXT = (
    "✅ **ОПЛАТА ПОДТВЕРЖДЕНА! ДОБРО ПОЖАЛОВАТЬ В АНТИВАВИЛОН.**\n\n"
    "📦 Ваш комплект скриптов и генераторов доступен для скачивания:\n"
    "• Полный архив ядра: https://t.me/c/antivavilon_core/1\n"
    "• Модуль FFmpeg-синтеза видео 9:16\n"
    "• Генератор бинаурального тета-ритма 432 Гц\n\n"
    "⚡ Инструкция по установке: распакуйте в Termux и запустите `python3 run.py`."
)

# Инициализация таблицы
conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS direct_sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT UNIQUE,
        user_id INTEGER,
        username TEXT,
        status TEXT,
        amount TEXT,
        created_at TEXT
    )
""")
conn.commit()
conn.close()

def send_message(chat_id, text, reply_markup=None):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    try:
        r = requests.post(f"{API_URL}/sendMessage", json=payload, timeout=15)
        return r.json()
    except Exception as e:
        print(f"Ошибка send_message: {e}")
        return None

def answer_callback(callback_id, text=None):
    try:
        requests.post(f"{API_URL}/answerCallbackQuery", json={"callback_query_id": callback_id, "text": text or ""}, timeout=10)
    except Exception:
        pass

def handle_updates():
    offset = 0
    print("🚀 Автономный бот-витрина AntiVavilon запущен (Long Polling)...")
    
    while True:
        try:
            res = requests.get(f"{API_URL}/getUpdates", params={"offset": offset, "timeout": 25}, timeout=30).json()
            if not res.get("ok"):
                time.sleep(2)
                continue

            for update in res.get("result", []):
                offset = update["update_id"] + 1

                # 1. Обработка обычных сообщений
                if "message" in update:
                    msg = update["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg.get("text", "")
                    user = msg.get("from", {})
                    username = user.get("username", user.get("first_name", "Клиент"))

                    # Фото или документ (чек от клиента)
                    if ("photo" in msg or "document" in msg) and chat_id != ADMIN_CHAT_ID:
                        caption = msg.get("caption", "")
                        send_message(chat_id, "⏳ Ваш чек принят! Администратор проверяет поступление средств. Доступ откроется автоматически через 1-3 минуты.")
                        
                        # Пересылаем чек админу с кнопками подтверждения
                        admin_text = (
                            f"🔔 **НОВЫЙ ЧЕК НА ПРОВЕРКУ!**\n\n"
                            f"• От: @{username} (ID: `{chat_id}`)\n"
                            f"• Сообщение: {caption or 'Без комментария'}\n\n"
                            f"Подтвердить выдачу товара?"
                        )
                        markup = {
                            "inline_keyboard": [
                                [
                                    {"text": "✅ Подтвердить и выдать", "callback_data": f"approve_{chat_id}"},
                                    {"text": "❌ Отклонить", "callback_data": f"reject_{chat_id}"}
                                ]
                            ]
                        }
                        
                        # Пересылаем медиа админу
                        if "photo" in msg:
                            file_id = msg["photo"][-1]["file_id"]
                            requests.post(f"{API_URL}/sendPhoto", json={
                                "chat_id": ADMIN_CHAT_ID,
                                "photo": file_id,
                                "caption": admin_text,
                                "parse_mode": "Markdown",
                                "reply_markup": json.dumps(markup)
                            }, timeout=15)
                        else:
                            file_id = msg["document"]["file_id"]
                            requests.post(f"{API_URL}/sendDocument", json={
                                "chat_id": ADMIN_CHAT_ID,
                                "document": file_id,
                                "caption": admin_text,
                                "parse_mode": "Markdown",
                                "reply_markup": json.dumps(markup)
                            }, timeout=15)
                        continue

                    # Команды бота
                    if text.startswith("/start") or "купить" in text.lower():
                        order_num = f"AV-{random.randint(1000, 9999)}"
                        welcome = (
                            "⚡ **AntiVavilon OS // Генератор нейро-резонанса**\n\n"
                            "Автономный видеоконвейер прямо на смартфоне: синтез дикторского голоса, генерация 432 Гц эмбиента и аудио-реактивных Shorts.\n\n"
                            f"💰 **Стоимость:** 490 ₽ / 2 500 ₸\n"
                            f"🆔 **Ваш заказ:** `{order_num}`\n\n"
                            "Нажмите кнопку ниже, чтобы перейти к оплате:"
                        )
                        markup = {
                            "inline_keyboard": [
                                [{"text": "💳 Получить реквизиты", "callback_data": f"pay_{order_num}"}]
                            ]
                        }
                        send_message(chat_id, welcome, markup)

                # 2. Обработка нажатий на инлайн-кнопки
                elif "callback_query" in update:
                    cq = update["callback_query"]
                    cq_id = cq["id"]
                    data = cq.get("data", "")
                    user_id = cq["from"]["id"]

                    # Клиент запросил реквизиты
                    if data.startswith("pay_"):
                        order_id = data.split("_")[1]
                        answer_callback(cq_id, "Реквизиты сформированы")
                        text_pay = (
                            f"{PAYMENT_DETAILS}\n\n"
                            f"⚠️ **Номер вашего заказа:** `{order_id}`\n\n"
                            "После перевода отправьте скриншот чека прямо в этот чат (как фото или файл)."
                        )
                        send_message(user_id, text_pay)

                    # Админ нажал «Подтвердить»
                    elif data.startswith("approve_"):
                        client_chat_id = int(data.split("_")[1])
                        answer_callback(cq_id, "Оплата подтверждена!")
                        
                        # Выдаём клиенту товар
                        send_message(client_chat_id, PRODUCT_PAYLOAD_TEXT)
                        
                        # Уведомляем админа
                        send_message(ADMIN_CHAT_ID, f"🎉 Товар успешно отправлен клиенту `{client_chat_id}`! Транзакция закрыта.")
                        
                        # Фиксируем в БД
                        conn = sqlite3.connect(DB_FILE)
                        cur = conn.cursor()
                        cur.execute("INSERT INTO direct_sales (order_id, user_id, status, amount, created_at) VALUES (?, ?, ?, ?, ?)",
                                    (f"DIRECT-{int(time.time())}", client_chat_id, "COMPLETED", "2500 KZT / 490 RUB", datetime.now().isoformat()))
                        conn.commit()
                        conn.close()

                    # Админ нажал «Отклонить»
                    elif data.startswith("reject_"):
                        client_chat_id = int(data.split("_")[1])
                        answer_callback(cq_id, "Отклонено")
                        send_message(client_chat_id, "❌ Платёж не найден или отклонен. Если произошла ошибка, свяжитесь с поддержкой.")
                        send_message(ADMIN_CHAT_ID, f"Оплата для `{client_chat_id}` отклонена.")

        except Exception as e:
            print(f"Ошибка в цикле: {e}")
            time.sleep(3)

if __name__ == "__main__":
    handle_updates()
