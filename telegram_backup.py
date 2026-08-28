import os
import tarfile
import requests
from datetime import datetime

TOKEN = ""
# Извлекаем ID из активного бота или ставим твой Telegram ID
ADMIN_CHAT_ID = "610202685" # Твой персональный ID (или любой зафиксированный chat_id)

BASE_DIR = os.path.expanduser('~/AntiVavilon')
BACKUP_DIR = os.path.expanduser('~/AntiVavilon/backups')
os.makedirs(BACKUP_DIR, exist_ok=True)

def create_and_send_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"a18_full_backup_{timestamp}.tar.gz"
    archive_path = os.path.join(BACKUP_DIR, archive_name)

    files_to_pack = [
        'pipeline.json',
        'data/finance.db',
        'telegram_bot_token.txt'
    ]

    with tarfile.open(archive_path, "w:gz") as tar:
        for f in files_to_pack:
            full_p = os.path.join(BASE_DIR, f)
            if os.path.exists(full_p):
                tar.add(full_p, arcname=f)

    url = f"https://api.telegram.org/bot{TOKEN}/sendDocument"
    caption = f"🛡 <b>A18 CORE AUTO-BACKUP</b>\n📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n📦 Файл: <code>{archive_name}</code>"
    
    try:
        with open(archive_path, 'rb') as doc:
            res = requests.post(url, data={"chat_id": ADMIN_CHAT_ID, "caption": caption, "parse_mode": "HTML"}, files={"document": doc}, timeout=10)
            
        if res.status_code == 200:
            print(f"✅ [BACKUP OK] Архив {archive_name} успешно ушел в Telegram (Chat: {ADMIN_CHAT_ID})!")
        else:
            print(f"⚠️ [BACKUP WARNING] Telegram ответил: {res.text}")
    except Exception as e:
        print(f"❌ [BACKUP ERROR] Ошибка отправки: {e}")

if __name__ == '__main__':
    create_and_send_backup()
