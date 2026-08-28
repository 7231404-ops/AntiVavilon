#!/usr/bin/env python3
import sqlite3
import datetime
import os
import glob
from a18_control_center import send_telegram_document

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_leads.db")
BACKUP_DIR = os.path.expanduser("~/AntiVavilon/db_snapshots")
MAX_BACKUPS = 10

def make_backup():
    if not os.path.exists(DB_PATH):
        print("ℹ️ База данных еще не создана.")
        return
    
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"a18_db_{timestamp}.db")
    
    try:
        # Hot-backup SQLite
        src_conn = sqlite3.connect(DB_PATH)
        src_conn.execute(f"VACUUM INTO '{backup_file}'")
        src_conn.close()
        print(f"✅ Горячий бэкап создан: {backup_file}")
        
        # Отправка файла бэкапа в Telegram
        send_telegram_document(
            backup_file, 
            caption=f"📦 **Автоматический бэкап БД A18 OS**\nДата: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        # Ротация
        backups = sorted(glob.glob(os.path.join(BACKUP_DIR, "a18_db_*.db")))
        while len(backups) > MAX_BACKUPS:
            oldest = backups.pop(0)
            os.remove(oldest)
            print(f"🗑️ Удален устаревший бэкап: {os.path.basename(oldest)}")
            
    except Exception as e:
        print(f"❌ Ошибка бэкапа: {e}")

if __name__ == "__main__":
    make_backup()
