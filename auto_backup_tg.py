import os
import requests
from datetime import datetime

DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')

def send_db_backup():
    if not os.path.exists(DB_PATH):
        return
        
    try:
        from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
        
        caption = f"💾 **АВТО-БЭКАП A18**\n🗓 _{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_"
        
        with open(DB_PATH, 'rb') as doc:
            files = {'document': doc}
            data = {'chat_id': ADMIN_CHAT_ID, 'caption': caption, 'parse_mode': 'Markdown'}
            requests.post(url, data=data, files=files)
            
    except Exception as e:
        print(f"Ошибка резервирования: {e}")

if __name__ == "__main__":
    send_db_backup()
