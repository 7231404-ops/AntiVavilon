#!/bin/bash
BACKUP_DIR="$HOME/AntiVavilon/data/log_archive"
LOG_DIR="$HOME/AntiVavilon/logs"
DATA_DIR="$HOME/AntiVavilon/data"

mkdir -p "$BACKUP_DIR"

# 1. Архивация тяжелых файлов логов, если они > 10MB
find "$LOG_DIR" "$DATA_DIR" -name "*.log" -size +10M | while read -r logfile; do
    FNAME=$(basename "$logfile")
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    tar -czf "$BACKUP_DIR/${FNAME}_${TIMESTAMP}.tar.gz" -C "$(dirname "$logfile")" "$FNAME"
    : > "$logfile" # Очистка файла без удаления дескриптора
done

# 2. Удаление архивов старше 7 дней
find "$BACKUP_DIR" -type f -name "*.tar.gz" -mtime +7 -delete

# 3. Чистка временных артефактов рендера и кэша
find "$HOME/AntiVavilon/runtime" -type f -name "*.tmp" -delete 2>/dev/null
find "$HOME/AntiVavilon" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
