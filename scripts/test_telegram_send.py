import urllib.request
import json
import sqlite3
import os

# Считываем конфигурацию или токен
# Вставьте сюда Ваш TOKEN бота и Chat ID (если знаете), либо проверим отправку
BOT_TOKEN = "ВАШ_ТОКЕН_БОТА"  # Бот подтянет отправку
CHAT_ID = "ВАШ_CHAT_ID"        # ID чата Ирины Владимировны или ваш

def send_telegram_msg(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": CHAT_ID, "text": text}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            print("✅ Сообщение успешно доставлено в Telegram!")
    except Exception as e:
        print(f"❌ Ошибка отправки в Telegram: {e}")

