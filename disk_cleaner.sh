#!/usr/bin/env bash
BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="$BASE_DIR/logs"

# 1. Проверка доступного места (порог 500 МБ)
AVAIL_MB=$(df -m "$BASE_DIR" | awk 'NR==2 {print $4}')

# 2. Ротация логов при превышении 5 МБ
find "$LOG_DIR" -type f -name "*.log" -size +5M | while read -r file; do
    tail -n 2000 "$file" > "${file}.tmp" && mv "${file}.tmp" "$file"
done

# 3. Если места критически мало (< 300 МБ) — чистим старые временные акты
if [ "$AVAIL_MB" -lt 300 ]; then
    find "$BASE_DIR/acts" -type f -mtime +30 -delete 2>/dev/null
fi
