import requests
from pathlib import Path

env_file = Path.home() / "AntiVavilon" / ".control_channel.env"
token = ""

if env_file.exists():
    for line in env_file.read_text().splitlines():
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            token = line.split("=", 1)[1].strip().strip('"').strip("'")
            break

if not token:
    print("[!] Токен не найден в .control_channel.env")
elif "ВАШ_НОВЫЙ" in token or "AAxxxx" in token:
    print(f"[!] В файле по-прежнему заглушка: {token}")
else:
    masked = token[:6] + "..." + token[-4:]
    print(f"[*] Проверка токена: {masked} (длина {len(token)})")
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=10)
        print(f"[*] HTTP статус: {r.status_code}")
        print(f"[*] Ответ Telegram: {r.text}")
    except Exception as e:
        print(f"[!] Ошибка сети: {e}")
