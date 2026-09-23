import urllib.request
import json
import re
from pathlib import Path

HOME = Path.home()
ENV_FILE = HOME / "AntiVavilon/tg_config.env"
TOKEN_PATTERN = re.compile(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b')

# 1. Поиск всех валидных токенов в файлах
found_tokens = set()
for ext in ["*.env", "*.py", "*.json", "*.sh", "*.txt", "*.yml", "*.yaml"]:
    for f in HOME.rglob(ext):
        if any(p in f.parts for p in [".cache", ".git", "site-packages", "__pycache__"]):
            continue
        try:
            content = f.read_text(errors="ignore")
            for match in TOKEN_PATTERN.findall(content):
                found_tokens.add(match)
        except Exception:
            continue

print(f"[*] Просканировано токенов: {len(found_tokens)}")

bound = False
for token in found_tokens:
    url = f"https://api.telegram.org/bot{token}/getUpdates?offset=-5"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonAutoBind/1.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if not data.get("ok"):
                continue
            
            results = data.get("result", [])
            for item in reversed(results):
                msg = item.get("message", {})
                text = msg.get("text", "")
                if "/start" in text:
                    chat = msg.get("chat", {})
                    chat_id = chat.get("id")
                    user = chat.get("first_name", "Оператор")
                    
                    # Сохраняем в конфиг
                    ENV_FILE.write_text(f'TG_BOT_TOKEN="{token}"\nTG_CHAT_ID="{chat_id}"\n')
                    print(f"\n[+] НАЙДЕН СИГНАЛ /start!")
                    print(f"[+] Бот с токеном: {token[:10]}...{token[-5:]}")
                    print(f"[+] Chat ID: {chat_id} ({user})")
                    
                    # Отправляем тестовое сообщение
                    send_url = f"https://api.telegram.org/bot{token}/sendMessage"
                    payload = json.dumps({
                        "chat_id": chat_id,
                        "text": f"🟢 [Anti-Vavilon] Связь установлена!\nОператор: {user}\nУзел: api.a18.systems\nСтатус: 24/7 Дежурство активно."
                    }).encode("utf-8")
                    send_req = urllib.request.Request(send_url, data=payload, headers={"Content-Type": "application/json"})
                    urllib.request.urlopen(send_req, timeout=4)
                    print("[+] Тестовое сообщение отправлено в Telegram чат!")
                    bound = True
                    break
            if bound:
                break
    except Exception:
        continue

if not bound:
    print("[-] Не удалось найти апдейт с /start среди найденных токенов.")
