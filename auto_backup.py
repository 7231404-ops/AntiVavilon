import sqlite3, datetime, os

print("💾 A18 BACKUP ENGINE: Создание горячего слепка БД...")

DB_PATH = "mustang_depot.db"
BACKUP_DIR = "backups_daily"

if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup_file = os.path.join(BACKUP_DIR, f"mustang_depot_backup_{now}.db")

try:
    conn = sqlite3.connect(DB_PATH)
    # Безопасное горячее копирование без остановки сервера
    conn.execute(f"VACUUM INTO '{backup_file}'")
    conn.close()
    print(f"✅ Горячий слепок БД успешно создан: {backup_file}")
except Exception as e:
    print(f"⚠️ Ошибка создания бэкапа: {e}")
