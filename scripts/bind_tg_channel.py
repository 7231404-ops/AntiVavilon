import urllib.request
import json
import re
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
token_file = BASE / "data" / "bot_token.txt"
token = token_file.read_text(encoding="utf-8").strip() if token_file.exists() else ""

if not token:
    print("[!] Токен не найден в data/bot_token.txt")
    exit(1)

# 1. Получаем свежие апдейты
url = f"https://api.telegram.org/bot{token}/getUpdates"
req = urllib.request.Request(url)
with urllib.request.urlopen(req, timeout=10) as r:
    data = json.loads(r.read().decode())

results = data.get("result", [])
if not results:
    print("[!] Сообщений пока нет. Убедитесь, что отправили /start именно этому боту.")
    exit(1)

# Находим последнее сообщение от Сергея Давыдова
chat_id = None
user_name = ""
for item in reversed(results):
    msg = item.get("message") or item.get("channel_post") or {}
    sender = msg.get("from", {})
    chat = msg.get("chat", {})
    text = msg.get("text", "")
    if "/start" in text or sender.get("first_name"):
        chat_id = str(chat.get("id"))
        user_name = f"{sender.get('first_name', '')} {sender.get('last_name', '')}".strip()
        break

if not chat_id:
    # fallback на самый последний chat_id
    last = results[-1]
    msg = last.get("message") or last.get("channel_post") or {}
    chat_id = str(msg.get("chat", {}).get("id"))

print(f"[✓] Найден диалог: {user_name} (chat_id: {chat_id})")

# 2. Сохраняем chat_id в data/chat_id.txt
chat_file = BASE / "data" / "chat_id.txt"
chat_file.write_text(chat_id, encoding="utf-8")
print(f"[✓] chat_id зафиксирован в {chat_file}")

# 3. Обновляем chat_id в scripts/tg_queue.py
queue_file = BASE / "scripts" / "tg_queue.py"
if queue_file.exists():
    content = queue_file.read_text(encoding="utf-8")
    content = re.sub(r'CHAT_ID\s*=\s*["\'].*?["\']', f'CHAT_ID = "{chat_id}"', content)
    queue_file.write_text(content, encoding="utf-8")
    print("[✓] scripts/tg_queue.py синхронизирован.")

# 4. Обновляем chat_id в scripts/daily_reporter.py
rep_file = BASE / "scripts" / "daily_reporter.py"
if rep_file.exists():
    content = rep_file.read_text(encoding="utf-8")
    content = re.sub(r'chat_id\s*=\s*["\'].*?["\']', f'chat_id = "{chat_id}"', content)
    rep_file.write_text(content, encoding="utf-8")
    print("[✓] scripts/daily_reporter.py синхронизирован.")

