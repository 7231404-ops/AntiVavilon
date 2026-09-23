import os, re, json, urllib.request, subprocess
from pathlib import Path

token_pattern = re.compile(r'([0-9]{8,10}:[a-zA-Z0-9_-]{35})')
found_tokens = set()

search_dirs = [
    Path.home() / "AntiVavilon",
    Path.home(),
    Path("/data/data/com.termux/files/usr/var/service"),
    Path("/data/data/com.termux/files/home/.config")
]

for base in search_dirs:
    if not base.exists():
        continue
    for root, dirs, files in os.walk(base):
        if ".git/objects" in root:
            continue
        for f in files:
            fpath = Path(root) / f
            try:
                if fpath.is_file() and fpath.stat().st_size < 3 * 1024 * 1024:
                    text = fpath.read_text(errors="ignore")
                    for match in token_pattern.findall(text):
                        found_tokens.add(match)
            except Exception:
                pass

# Git-коммиты
try:
    log_raw = subprocess.check_output(
        ["git", "-C", str(Path.home() / "AntiVavilon"), "log", "-p", "-n", "80"],
        text=True, errors="ignore"
    )
    for match in token_pattern.findall(log_raw):
        found_tokens.add(match)
except Exception:
    pass

print(f"[*] Найдено кандидатов токенов: {len(found_tokens)}", flush=True)

valid_token = None
for t in found_tokens:
    try:
        url = f"https://api.telegram.org/bot{t}/getMe"
        req = urllib.request.Request(url, headers={"User-Agent": "A18-Finder/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok"):
                username = data.get("result", {}).get("username")
                print(f"[+] НАЙДЕН РАБОЧИЙ ТОКЕН: @{username}")
                valid_token = t
                break
    except Exception:
        pass

if valid_token:
    Path("bot_token.txt").write_text(valid_token + "\n")
    content = f'TELEGRAM_BOT_TOKEN="{valid_token}"\nTELEGRAM_CHAT_ID=""\n'
    (Path.home() / "AntiVavilon" / ".control_channel.env").write_text(content)
    (Path.home() / ".control_channel.env").write_text(content)
    print("[+] Файлы конфигурации обновлены!")
else:
    print("[-] Рабочий токен среди кандидатов не обнаружен.")
