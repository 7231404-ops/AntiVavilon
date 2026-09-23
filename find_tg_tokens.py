import re
import urllib.request
import json
from pathlib import Path

TOKEN_PATTERN = re.compile(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b')
HOME = Path.home()

print("🔍 Сканирование файлов Termux на наличие токенов Telegram...")
found_tokens = set()

# Проверяем типовые места и файлы конфигураций/кода
for ext in ["*.env", "*.py", "*.json", "*.sh", "*.txt", "*.yml", "*.yaml"]:
    for file_path in HOME.rglob(ext):
        # Пропускаем кэш и тяжелые виртуальные окружения
        if any(p in file_path.parts for p in [".cache", ".git", "site-packages", "__pycache__"]):
            continue
        try:
            content = file_path.read_text(errors="ignore")
            for match in TOKEN_PATTERN.findall(content):
                found_tokens.add((match, str(file_path.relative_to(HOME))))
        except Exception:
            continue

if not found_tokens:
    print("[-] Токены ботов в локальных файлах не обнаружены.")
    exit(0)

print(f"\n[+] Найдено потенциальных токенов: {len(found_tokens)}\n" + "="*65)

valid_bots = []
for token, src_file in found_tokens:
    url = f"https://api.telegram.org/bot{token}/getMe"
    req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonTokenFinder/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok"):
                bot_info = data["result"]
                username = bot_info.get("username", "Без username")
                name = bot_info.get("first_name", "Без имени")
                print(f"🤖 БОТ: @{username} ({name})")
                print(f"   ├─ Файл: {src_file}")
                print(f"   └─ Токен: {token}\n")
                valid_bots.append((token, username))
    except Exception:
        # Невалидный или отозванный токен
        continue

print("="*65)
if valid_bots:
    print(f"✅ Найдено активных ботов: {len(valid_bots)}")
else:
    print("[-] Активных токенов не найдено.")
