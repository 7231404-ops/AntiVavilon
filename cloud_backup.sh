#!/bin/bash
BACKUP_DIR="$HOME/AntiVavilon/data"
DB_PATH="$BACKUP_DIR/mustang_depot.db"
REMOTE_NAME="gdrive2"
REMOTE_FOLDER="AntiVavilon_Backups"

# Создание локального дампа перед отправкой
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/backup_${TIMESTAMP}.db"

if [ -f "$DB_PATH" ]; then
    cp "$DB_PATH" "$BACKUP_FILE"
    # Синхронизация с облаком Google Drive
    rclone copy "$BACKUP_FILE" "$REMOTE_NAME:$REMOTE_FOLDER" --quiet
    # Удаление локальных дампов старше 7 дней для экономии памяти
    find "$BACKUP_DIR" -name "backup_*.db" -mtime +7 -delete
fi
