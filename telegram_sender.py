import os
import requests
from dotenv import load_dotenv

load_dotenv()

def send_message(chat_id, text, token=None):
    """Отправка сообщения в Telegram"""
    if token is None:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not token or not chat_id:
        print("⚠️ TELEGRAM_BOT_TOKEN или CHAT_ID не настроен")
        return False
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=15)
        if response.status_code == 200:
            print("✅ Сообщение успешно отправлено в Telegram")
            return True
        else:
            print(f"❌ Ошибка Telegram API: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка при отправке в Telegram: {e}")
        return False
