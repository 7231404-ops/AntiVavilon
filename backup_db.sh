#!/data/data/com.termux/files/usr/bin/bash

# Абсолютные пути для надёжной работы в cron и вручную
BASE_DIR="/data/data/com.termux/files/home/AntiVavilon"
DB_PATH="$BASE_DIR/data/leads_crm.db"
BACKUP_DIR="$BASE_DIR/backups"
DATE=$(date +"%Y-%m-%d_%H-%M")
BACKUP_FILE="$BACKUP_DIR/leads_crm_$DATE.db"

mkdir -p "$BACKUP_DIR"

if [ -f "$DB_PATH" ]; then
    sqlite3 "$DB_PATH" ".backup '$BACKUP_FILE'"
    chmod 600 "$BACKUP_FILE"
    echo "[OK] Бэкап создан: $BACKUP_FILE"

    # Удаляем бэкапы старше 14 дней
    find "$BACKUP_DIR" -name "leads_crm_*.db" -type f -mtime +14 -delete
else
    echo "[ERROR] Файл базы $DB_PATH не найден!"
    exit 1
fi
