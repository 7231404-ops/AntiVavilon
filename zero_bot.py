import os, requests
from zero_briefing import generate_briefing

def load_env():
    env_path = os.path.expanduser('~/AntiVavilon/.env')
    config = {}
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    k, v = line.strip().split('=', 1)
                    config[k] = v.strip('"\'')
    return config

def send_telegram_briefing():
    config = load_env()
    token = config.get("TELEGRAM_TOKEN")
    chat_id = config.get("CHAT_ID")
    
    if not token or "ВСТАВЬТЕ" in token:
        print("❌ Ошибка: Впишите токен и chat_id в файл ~/AntiVavilon/.env")
        return
        
    briefing_text = generate_briefing()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": f"<pre>{briefing_text}</pre>",
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print("🚀 Сводка успешно отправлена в Telegram!")
        else:
            print(f"⚠️ Ошибка отправки: {response.text}")
    except Exception as e:
        print(f"❌ Сбой сети: {e}")

if __name__ == '__main__':
    send_telegram_briefing()
