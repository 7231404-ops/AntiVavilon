#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCHIVE_DIR="${BASE_DIR}/var/archive"
LOG_FILE="${BASE_DIR}/var/clearing_cron.log"

# Удаление файлов архива выписок старше 30 дней
if [ -d "${ARCHIVE_DIR}" ]; then
    find "${ARCHIVE_DIR}" -type f -name "*.processed" -mtime +30 -delete
fi

# Усечение cron лога до последних 1000 строк при объеме > 10МБ
if [ -f "${LOG_FILE}" ]; then
    SIZE=$(stat -c%s "${LOG_FILE}" 2>/dev/null || stat -f%z "${LOG_FILE}" 2>/dev/null || echo 0)
    if [ "$SIZE" -gt 10485760 ]; then
        tail -n 1000 "${LOG_FILE}" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "${LOG_FILE}"
    fi
fi
