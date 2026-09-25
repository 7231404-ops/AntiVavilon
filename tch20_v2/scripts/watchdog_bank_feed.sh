#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INBOX_DIR="${BASE_DIR}/var/inbox"
ARCHIVE_DIR="${BASE_DIR}/var/archive"
KEY="${TCH20_VERIFICATION_KEY:-TCH20_TREASURY_MASTER_KEY_2026}"

mkdir -p "${INBOX_DIR}" "${ARCHIVE_DIR}"

shopt -s nullglob
FILES=("${INBOX_DIR}"/*.txt)

if [ ${#FILES[@]} -eq 0 ]; then
    exit 0
fi

for FILE in "${FILES[@]}"; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Запуск клиринга: ${FILE}"
    if python3 "${BASE_DIR}/scripts/process_bank_statement.py" "${FILE}" "${KEY}"; then
        TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
        mv "${FILE}" "${ARCHIVE_DIR}/$(basename "${FILE}").${TIMESTAMP}.processed"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Файл успешно архивирован."
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Ошибка обработки ${FILE}, оставлен в inbox." >&2
    fi
done
