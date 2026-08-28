import sqlite3
import os
import time
from datetime import datetime

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db'
LOG_PATH = '/data/data/com.termux/files/home/AntiVavilon/reports_history.log'
BACKUP_DIR = '/data/data/com.termux/files/home/AntiVavilon/backups/'

def run_chronos():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    try:
        # 1. Считаем реальные цели
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM enterprises")
        count = cursor.fetchone()[0]
        conn.close()
        
        # 2. Делаем физический бэкап СУБД
        if os.path.exists(DB_PATH):
            backup_path = f"{BACKUP_DIR}mustang_{timestamp}.db"
            with open(DB_PATH, 'rb') as src, open(backup_path, 'wb') as dst:
                dst.write(src.read())
        
        # 3. Пишем в лог Радиоконтура для v3.5 Глубокой диагностики
        log_entry = f"[{datetime.now().isoformat()}] Репортаж Хроноса. Матрица: {count} узлов. Бэкап создан.\n"
        with open(LOG_PATH, 'a', encoding='utf-8') as log_file:
            log_file.write(log_entry)
            
        print(f"[🟢 ХРОНОС] Зафиксирован слепок матрицы. Узлов: {count}")
    except Exception as e:
        with open(LOG_PATH, 'a', encoding='utf-8') as log_file:
            log_file.write(f"[{datetime.now().isoformat()}] Ошибка Хроноса: {e}\n")

# Бесконечный цикл автономного диспетчера отчетов (интервал: 4 часа)
print("[⏳] Хронос А18 запущен в контуре...")
while True:
    run_chronos()
    time.sleep(14400) # 4 часа в секундах
