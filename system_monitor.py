import os
import sys
import sqlite3
import shutil
import zipfile
from datetime import datetime

# Привязка к реальной физической структуре проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sales_crm.db")  # Перенаправлено на реальную БД
LOG_PATH = os.path.join(BASE_DIR, "bot.log")        # Перенаправлено на активный лог
MAX_LOG_SIZE_MB = 5.0

def check_database_integrity():
    """Проверка целостности ядра данных (SQLite)"""
    if not os.path.exists(DB_PATH):
        return f"⚠️ База данных '{os.path.basename(DB_PATH)}' отсутствует."
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("PRAGMA integrity_check;")
        result = cursor.fetchone()[0]
        conn.close()
        if result == "ok":
            return f"🟢 Целостность БД [{os.path.basename(DB_PATH)}] подтверждена (PRAGMA: ok)"
        else:
            return f"🔴 Обнаружено повреждение структуры данных в БД: {result}"
    except Exception as e:
        return f"🔴 Критическая ошибка доступа к БД: {e}"

def manage_log_rotation():
    """Сжатие разросшихся логов (Защита памяти устройства)"""
    if not os.path.exists(LOG_PATH):
        return f"⚪ Активный лог-файл '{os.path.basename(LOG_PATH)}' еще не создан."
    
    size_mb = os.path.getsize(LOG_PATH) / (1024 * 1024)
    if size_mb > MAX_LOG_SIZE_MB:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = os.path.join(BASE_DIR, f"bot_log_archive_{timestamp}.zip")
        
        try:
            with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(LOG_PATH, os.path.basename(LOG_PATH))
            
            with open(LOG_PATH, 'w') as f:
                f.truncate(0)
                
            return f"⚡ Лог превысил лимит. Успешно сжат в архив: {os.path.basename(archive_name)}"
        except Exception as e:
            return f"🔴 Сбой ротации логов: {e}"
    
    return f"🟢 Состояние логов в норме ({size_mb * 1024:.2f} КБ / лимит {MAX_LOG_SIZE_MB} МБ)"

def check_system_resources():
    """Контроль свободного места в окружении Termux"""
    total, used, free = shutil.disk_usage(BASE_DIR)
    free_gb = free / (1024 * 1024 * 1024)
    if free_gb < 1.0:
        return f"🚨 КРИТИЧЕСКИЙ ЛИМИТ ПАМЯТИ! Свободно всего {free_gb:.2f} ГБ"
    return f"🟢 Свободное место на накопителе: {free_gb:.2f} ГБ"

def main():
    print(f"=== СЛАВЯНСКИЙ ДОЗОРНЫЙ // {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} ===")
    print(check_system_resources())
    print(check_database_integrity())
    print(manage_log_rotation())
    print("==================================================")

if __name__ == "__main__":
    main()
