import re
import json
import urllib.request
from pathlib import Path

HOME = Path.home()
ENV_FILE = HOME / "AntiVavilon/tg_config.env"
SHERIFF_FILE = HOME / "AntiVavilon/sheriff_telemetry.py"

content = SHERIFF_FILE.read_text(errors="ignore") if SHERIFF_FILE.exists() else ""
match = re.search(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b', content)

if not match:
    for f in (HOME / "AntiVavilon").rglob("*.*"):
        c = f.read_text(errors="ignore")
        m = re.search(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b', c)
        if m:
            match = m
            break

if not match:
    print("[-] Токен @a18_sheriff_bot не найден в файлах.")
    exit(1)

token = match.group(1)
print(f"[*] Токен бота: {token[:8]}...{token[-4:]}")

url = f"https://api.telegram.org/bot{token}/getUpdates"
req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonSheriff/1.0"})

try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        results = data.get("result", [])
        if not results:
            print("\n[-] В боте пока нет входящих сообщений.")
            exit(0)

        last_item = results[-1]
        msg = last_item.get("message") or last_item.get("channel_post") or last_item.get("edited_message", {})
        chat = msg.get("chat", {})
        chat_id = chat.get("id")
        user = chat.get("first_name") or chat.get("title") or "Сергей Петрович"

        if not chat_id:
            print("[-] Не удалось извлечь chat_id.")
            exit(1)

        # Сохранение конфигурации
        ENV_FILE.write_text(f'TG_BOT_TOKEN="{token}"\nTG_CHAT_ID="{chat_id}"\n')
        print(f"\n[+] СВЯЗКА УСПЕШНО УСТАНОВЛЕНА!")
        print(f"[+] Бот: @a18_sheriff_bot")
        print(f"[+] Chat ID: {chat_id} ({user})")
        print(f"[+] Конфигурация записана в {ENV_FILE}")

        # Отправка тестового рапорта
        send_url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = json.dumps({
            "chat_id": chat_id,
            "text": f"🟢 [Anti-Vavilon // Шериф]\nСвязь с узлом api.a18.systems установлена.\nОператор: {user}\nСтатус: 24/7 Дежурство активно."
        }).encode("utf-8")
        send_req = urllib.request.Request(send_url, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(send_req, timeout=5)
        print("[+] Контрольное сообщение успешно доставлено в Telegram!")

except Exception as e:
    print(f"[-] Ошибка Telegram API: {e}")
