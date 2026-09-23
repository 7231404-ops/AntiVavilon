import os
import subprocess
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

HTML_PATH = os.path.expanduser("~/AntiVavilon/kaspi_showcase.html")
OUT_IMG = os.path.expanduser("~/AntiVavilon/media/kaspi_mockup.png")
os.makedirs(os.path.dirname(OUT_IMG), exist_ok=True)

# 1. Рендер скриншота через Headless Chromium
cmd = [
    "chromium-browser",
    "--headless",
    "--disable-gpu",
    "--no-sandbox",
    "--window-size=600,1000",
    f"--screenshot={OUT_IMG}",
    f"file://{HTML_PATH}"
]

print("📸 Рендер чистого кадра UI...")
try:
    subprocess.run(cmd, check=True)
    print(f"✅ Скриншот готов: {OUT_IMG}")
except Exception as e:
    # Запасной вариант рендера, если chromium зовется chromium
    cmd[0] = "chromium"
    subprocess.run(cmd, check=True)

# 2. Отправка в Telegram
if BOT_TOKEN and ADMIN_ID and os.path.exists(OUT_IMG):
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendPhoto"
    with open(OUT_IMG, "rb") as pf:
        requests.post(url, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": "📱 **ТЕСТОВЫЙ КАДР UI: IPHONE 16 PRO + KASPI PUSH**\nОценка типографики, скруглений и теней.",
            "parse_mode": "Markdown"
        }, files={"photo": pf}, timeout=60)
    print("🚀 Кадр отправлен в Telegram!")
