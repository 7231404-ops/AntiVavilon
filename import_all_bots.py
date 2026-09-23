import re
import json
import urllib.request
import secrets
from pathlib import Path
from db import get_db, init_db

HOME = Path.home()
init_db()

TOKEN_PATTERN = re.compile(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b')
found_tokens = set()

print("🔍 Поиск и верификация ботов для реестра...")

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

added_count = 0
with get_db() as conn:
    for token in sorted(found_tokens):
        # Проверяем живой ли бот через getMe
        url = f"https://api.telegram.org/bot{token}/getMe"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonImporter/1.0"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("ok"):
                    bot = data["result"]
                    username = bot.get("username", f"bot_{token[:8]}")
                    first_name = bot.get("first_name", "Bot")
                    
                    # Генерируем уникальный API-токен для шлюза
                    api_key = f"sk-a18-{username.lower()}-{secrets.token_hex(4)}"
                    client_label = f"TG_BOT: @{username}"
                    
                    # Записываем в базу, если такого клиента ещё нет
                    exists = conn.execute("SELECT 1 FROM clients WHERE client_name = ?", (client_label,)).fetchone()
                    if not exists:
                        conn.execute("""
                            INSERT INTO clients (token, client_name, balance_usd, rate_per_1k, is_active)
                            VALUES (?, ?, 10.0, 0.0020, 1)
                        """, (api_key, client_label))
                        added_count += 1
                        print(f" [✓] Добавлен: @{username:<25} -> API-Key: {api_key}")
        except Exception:
            continue

print("="*70)
print(f"✅ Успешно импортировано новых ботов в шлюз: {added_count}")
