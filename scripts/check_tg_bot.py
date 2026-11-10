import urllib.request
import json
from pathlib import Path

token_file = Path("/data/data/com.termux/files/home/AntiVavilon/data/bot_token.txt")
token = token_file.read_text(encoding="utf-8").strip() if token_file.exists() else ""

if not token:
    print("[!] Токен не найден в data/bot_token.txt")
    exit(1)

print(f"Token: {token[:10]}...{token[-5:]}")

# 1. getMe
try:
    url = f"https://api.telegram.org/bot{token}/getMe"
    with urllib.request.urlopen(url, timeout=10) as r:
        me = json.loads(r.read().decode()).get("result", {})
        bot_user = me.get("username", "")
        bot_name = me.get("first_name", "")
        print(f"[✓] Бот найден: @{bot_user} ({bot_name})")
except Exception as e:
    print(f"[!] Ошибка getMe: {e}")

# 2. getUpdates
try:
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    with urllib.request.urlopen(url, timeout=10) as r:
        upd = json.loads(r.read().decode())
        results = upd.get("result", [])
        if results:
            last = results[-1]
            msg = last.get("message") or last.get("channel_post") or {}
            sender = msg.get("from", {})
            chat = msg.get("chat", {})
            print(f"[✓] Актуальный chat_id: {chat.get('id')}")
            print(f"    Отправитель: {sender.get('first_name')} (@{sender.get('username')})")
            print(f"    Тип: {chat.get('type')}, Текст: {msg.get('text')}")
        else:
            print("[!] Очередь getUpdates пуста.")
            print(f"--> Откройте бота в Telegram и отправьте ему команду /start или любое слово.")
except Exception as e:
    print(f"[!] Ошибка getUpdates: {e}")
