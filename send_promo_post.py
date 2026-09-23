import os
import urllib.request
import urllib.parse
import json

def get_env():
    env = {}
    if os.path.exists('.env'):
        with open('.env') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    env[k.strip()] = v.strip()
    return env

cfg = get_env()
token = cfg.get("TELEGRAM_BOT_TOKEN") or cfg.get("BOT_TOKEN")
chat_id = cfg.get("TELEGRAM_CHAT_ID") or cfg.get("CHAT_ID") or cfg.get("ADMIN_ID")

text = """⚡ <b>Замечали, как нейросеть соглашается с любой чушью?</b>

Вы даёте ей слабый текст или сомнительную идею, а она отвечает: <i>«Отличный план! Это гениально!»</i>. 

Это называется <b>сикофантией</b> — модели обучали нравиться человеку, а не решать боевые задачи.

Второй капкан — <b>дрейф контекста (context drift)</b>. Стоит клиенту увести диалог в сторону на 3 шага, как «умный бот» забывает сценарий, путает цены и сливает сделку. 90% самодельных ботов — это цифровой мусор, жрущий токены.

Если строить процессы на иллюзиях ИИ, это дом на песке. Завтра разберём архитектуру ассистента с жёстким иммунитетом к дрейфу и лести, который удерживает цель в 100% случаев.

0 + 0 = 1. На связи.
👉 https://growthsystemquest.com"""

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = json.dumps({
    "chat_id": chat_id,
    "text": text,
    "parse_mode": "HTML"
}).encode('utf-8')

req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req) as resp:
        print("✅ Пост успешно отправлен в Telegram!")
except Exception as e:
    print(f"❌ Ошибка отправки: {e}")
