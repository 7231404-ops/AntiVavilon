import os, sys, requests

BASE_DIR = os.path.expanduser('~/AntiVavilon')
sys.path.insert(0, BASE_DIR)

def notify(message, target="admin", channel="tg"):
    from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
    if channel == "tg":
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        try:
            requests.post(url, data={'chat_id': ADMIN_CHAT_ID, 'text': message, 'parse_mode': 'Markdown'}, timeout=5)
            return True
        except Exception as e:
            print(f"❌ Notification Error: {e}")
            return False
    return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        notify(sys.argv[1])
