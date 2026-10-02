#!/usr/bin/env python3
import urllib.request
import urllib.parse
import json
import os
import sys

env_path = os.path.expanduser("~/AntiVavilon/config/.telegram.env")
env = {}
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                env[k.strip()] = v.strip().strip("\"'")

token = env.get("TELEGRAM_BOT_TOKEN")
chat_id = env.get("TELEGRAM_CHAT_ID")

if not token or not chat_id:
    print("❌ Ошибка: не найдены TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID в .telegram.env")
    sys.exit(1)

habr_url = sys.argv[1] if len(sys.argv) > 1 else "https://habr.com"

text = f"""🔥 НОВАЯ СТАТЬЯ: 53 инцидента до нуля: как поднять верифицированный автономный узел на Android

Реальный кейс построения суверенной 24/7 инфраструктуры на базе Termux, SQLite и системы Evidence Gate без облачных костылей:
• Преодоление дрейфа схемы данных
• Нулевой компромисс в телеметрии и мониторинге
• Жесткая автоматизация смен и отчетов

Читать полностью на Хабре:
{habr_url}"""

data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data)

try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        if res.get("ok"):
            print("✅ Анонс статьи успешно опубликован в Telegram!")
        else:
            print(f"❌ Ошибка API: {res}")
except Exception as e:
    print(f"❌ Ошибка отправки: {e}")
