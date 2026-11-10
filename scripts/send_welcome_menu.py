#!/usr/bin/env python3
import os
import json
import urllib.request

TOKEN_FILE = os.path.expanduser("~/AntiVavilon/data/bot_token.txt")
CHAT_ID = "1853566764"

if not os.path.exists(TOKEN_FILE):
    print("❌ Файл токена не найден")
    exit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token = f.read().strip()

text_payload = (
    "Добро пожаловать в контур прикладной аналитики <b>Citadel A18</b> 👋\n\n"
    "Здесь нет сухой теории. Только рабочие инструменты, боевые скрипты мониторинга цен Kaspi и пайплайны данных.\n\n"
    "<b>Выберите сценарий:</b>"
)

keyboard = {
    "inline_keyboard": [
        [
            {"text": "📊 Мониторинг Kaspi (Скрипты)", "callback_data": "route_kaspi"}
        ],
        [
            {"text": "🧠 Архитектура AntiVavilon", "callback_data": "route_antivavilon"}
        ],
        [
            {"text": "💼 Финтех-аналитика & Карьера", "callback_data": "route_career"}
        ]
    ]
}

data = {
    "chat_id": CHAT_ID,
    "text": text_payload,
    "parse_mode": "HTML",
    "reply_markup": keyboard
}

req = urllib.request.Request(
    f"https://api.telegram.org/bot{token}/sendMessage",
    data=json.dumps(data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        result = json.loads(resp.read().decode())
        if result.get("ok"):
            print("✅ Интерактивное приветствие с кнопками доставлено в Telegram!")
        else:
            print(f"❌ Ошибка Telegram: {result}")
except Exception as e:
    print(f"❌ Сбой сети: {e}")
