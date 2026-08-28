import os
import urllib.request
import json

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
WEB_URL = "https://gonna-delivers-sydney-offered.trycloudflare.com"

def set_telegram_webapp_button():
    if not BOT_TOKEN:
        print("ℹ️ BOT_TOKEN не указан в .env. Настройка кнопки Web App пропущена.")
        return
        
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setChatMenuButton"
    payload = {
        "menu_button": {
            "type": "web_app",
            "text": "📻 Открыть Пульт",
            "web_app": {
                "url": WEB_URL
            }
        }
    }
    
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                print("✅ Кнопка Telegram Mini App «📻 Открыть Пульт» успешно установлена в боте!")
    except Exception as e:
        print(f"⚠️ Ошибка настройки Menu Button: {e}")

if __name__ == "__main__":
    set_telegram_webapp_button()
