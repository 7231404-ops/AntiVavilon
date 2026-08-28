import requests
import time
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
TOKEN_FILE = BASE / "telegram_bot_token.txt"
CHAT_IDS_FILE = BASE / "telegram_chat_ids.txt"
MESSAGES_FILE = BASE / "sales/outreach_messages.txt"

def main():
    token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    if token.startswith("ЗАМЕНИ"):
        print("❌ Впиши реальный токен бота в telegram_bot_token.txt")
        return

    chat_ids = [line.strip() for line in open(CHAT_IDS_FILE, encoding="utf-8") if line.strip()]
    if not chat_ids:
        print("❌ Список chat_id пуст. Заполни telegram_chat_ids.txt")
        return

    content = open(MESSAGES_FILE, encoding="utf-8").read()
    blocks = content.split("=== ")[1:]
    messages = []
    for b in blocks:
        parts = b.split("\n\n", 1)
        if len(parts) > 1:
            messages.append(parts[1].strip())
        else:
            messages.append(b.strip())

    if len(messages) < len(chat_ids):
        print(f"⚠️ Сообщений меньше ({len(messages)}), чем chat_id ({len(chat_ids)}). Будут отправлены только первые {len(messages)}.")
    elif len(messages) > len(chat_ids):
        print(f"⚠️ Сообщений больше ({len(messages)}), чем chat_id ({len(chat_ids)}). Лишние сообщения не будут отправлены.")

    for i, (chat_id, text) in enumerate(zip(chat_ids, messages), 1):
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = {"chat_id": chat_id, "text": text}
        try:
            resp = requests.post(url, data=data, timeout=10)
            if resp.status_code == 200:
                print(f"✅ [{i}/{len(chat_ids)}] Отправлено в {chat_id}")
            else:
                print(f"❌ [{i}/{len(chat_ids)}] Ошибка {resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            print(f"❌ [{i}/{len(chat_ids)}] Исключение: {e}")
        time.sleep(2)

if __name__ == "__main__":
    main()

