import re
import json
import urllib.request
import secrets
from pathlib import Path
from db import get_db, init_db

HOME = Path.home()
init_db()

TOKEN_PATTERN = re.compile(r'\b(\d{8,10}:[A-Za-z0-9_-]{35})\b')
raw_tokens = {}

print("🔍 Глубокое сканирование всех файлов в Termux...")

# Сканируем вообще все текстовые файлы без фильтра расширений
for f in HOME.rglob("*"):
    if not f.is_file():
        continue
    # Пропускаем только бинарники git и системный кэш
    if any(p in f.parts for p in [".git", "node_modules", "site-packages"]):
        continue
    try:
        # Читаем до 512 КБ на файл для скорости
        content = f.read_bytes()[:524288].decode("utf-8", errors="ignore")
        for match in TOKEN_PATTERN.findall(content):
            if match not in raw_tokens:
                raw_tokens[match] = str(f.relative_to(HOME))
    except Exception:
        continue

print(f"[+] Извлечено уникальных сигнатур токенов: {len(raw_tokens)}")
print("="*80)
print(f"{'USERNAME / ИМЯ':<30} | {'СТАТУС':<12} | {'ФАЙЛ-ИСТОЧНИК'}")
print("="*80)

imported = 0
with get_db() as conn:
    for token, source_file in raw_tokens.items():
        url = f"https://api.telegram.org/bot{token}/getMe"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonDeepScan/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("ok"):
                    bot = data["result"]
                    uname = f"@{bot.get('username', 'noname')}"
                    title = bot.get("first_name", "")
                    label = f"{uname} ({title})"[:30]
                    
                    # Регистрация в шлюзе
                    client_label = f"TG_BOT: {uname}"
                    exists = conn.execute("SELECT token FROM clients WHERE client_name = ?", (client_label,)).fetchone()
                    
                    if not exists:
                        api_key = f"sk-a18-{bot.get('username', 'bot').lower()}-{secrets.token_hex(4)}"
                        conn.execute("""
                            INSERT INTO clients (token, client_name, balance_usd, rate_per_1k, is_active)
                            VALUES (?, ?, 10.0, 0.0020, 1)
                        """, (api_key, client_label))
                        imported += 1
                        status_str = "\033[32mНОВЫЙ [✓]\033[0m"
                    else:
                        status_str = "\033[36mВ БАЗЕ [=]\033[0m"

                    print(f"{label:<30} | {status_str:<21} | {source_file}")
                else:
                    print(f"{token[:15]}...{'':<12} | \033[31mINVALID\033[0m      | {source_file}")
        except Exception:
            print(f"{token[:15]}...{'':<12} | \033[31mOFFLINE/ERR\033[0m  | {source_file}")

print("="*80)
print(f"📊 Добавлено новых ботов в реестр шлюза: {imported}\n")
