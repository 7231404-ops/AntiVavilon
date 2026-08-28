import os
import tarfile
import urllib.request
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

def make_backup():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"a18_backup_{stamp}.tar.gz"
    archive_path = os.path.join(BACKUP_DIR, archive_name)
    
    files_to_pack = [
        "a18_docflow.db", "mustang_depot.db", ".env", "registry",
        "docs/generated", "docs/commercial", "data"
    ]
    
    print(f"\n📦 [A18 Backup] Создание ночного архива: {archive_name}...")
    with tarfile.open(archive_path, "w:gz") as tar:
        for f in files_to_pack:
            full = os.path.join(BASE_DIR, f)
            if os.path.exists(full):
                tar.add(full, arcname=f)
                print(f" • Заархивирован: {f}")
                
    size_kb = os.path.getsize(archive_path) / 1024
    print(f"✅ Локальный бэкап сохранен: {archive_path} ({size_kb:.1f} КБ)")
    
    # Отправка бэкапа в Telegram
    bot_token = os.getenv("BOT_TOKEN", "")
    chat_id = os.getenv("ADMIN_CHAT_ID", os.getenv("TELEGRAM_CHAT_ID", ""))
    
    if bot_token and chat_id:
        print("📤 Отправка резервной копии в Telegram...")
        url = f"https://api.telegram.org/bot{bot_token}/sendDocument"
        boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
        
        with open(archive_path, 'rb') as f:
            data = f.read()

        body = bytearray()
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n🛡 Авто-бэкап A18 Systems ({stamp})\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{archive_name}"\r\nContent-Type: application/gzip\r\n\r\n'.encode('utf-8'))
        body.extend(data)
        body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

        req = urllib.request.Request(url, data=body)
        req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    print("✅ Бэкап успешно доставлен в ваш Telegram-чат!")
        except Exception as e:
            print(f"⚠️ Ошибка отправки в TG: {e}")
    else:
        print("ℹ️ Telegram-токен не задан в .env, копия сохранена в папку backups/")

if __name__ == "__main__":
    make_backup()
