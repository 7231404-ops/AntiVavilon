import re
#!/usr/bin/env python3
import os
import time
import requests

# Токен вашего бота (или заглушка для локального приема)
BOT_TOKEN = "***REMOVED_A18_OLD_1***"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

MEDIA_DIR = "/data/data/com.termux/files/home/AntiVavilon/media"
REQUESTS_DIR = f"{MEDIA_DIR}/music/songs"

print("🤖 Telegram-бот Радио ТЮБИТЕЙКА запущен и ждет заказов...")

def check_updates():
    offset = 0
    while True:
        try:
            res = requests.get(f"{API_URL}/getUpdates?offset={offset}&timeout=20", timeout=25)
            if res.status_code == 200:
                data = res.json()
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    msg = update.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = re.sub(r'[​‌‍﻿ ]', '', msg.get("text", "")).strip()

                    if text.startswith("/start"):
                        requests.post(f"{API_URL}/sendMessage", json={
                            "chat_id": chat_id,
                            "text": "📻 Привет от Радио ТЮБИТЕЙКА (Костанай)!\n\nОтправь название песни или привет для эфира — и мы поставим его в ротацию!"
                        })
                    elif text:
                        requests.post(f"{API_URL}/sendMessage", json={
                            "chat_id": chat_id,
                            "text": f"✅ Заявка принята: «{text}». Трек отправлен DJ на обработку!"
                        })
        except Exception:
            pass
        time.sleep(3)

if __name__ == "__main__":
    if BOT_TOKEN != "***REMOVED_A18_OLD_1***":
        check_updates()
    else:
        print("💡 Для активации реального бота укажите API Token в tubeteika_tg_bot.py")
