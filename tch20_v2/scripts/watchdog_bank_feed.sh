#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INBOX_DIR="${BASE_DIR}/var/inbox"
ARCHIVE_DIR="${BASE_DIR}/var/archive"
ACTS_DIR="${BASE_DIR}/acts"
KEY="${TCH20_VERIFICATION_KEY:-TCH20_TREASURY_MASTER_KEY_2026}"
NOTIFIER="${BASE_DIR}/scripts/notify_telegram.py"

mkdir -p "${INBOX_DIR}" "${ARCHIVE_DIR}" "${ACTS_DIR}"

shopt -s nullglob
FILES=("${INBOX_DIR}"/*.txt)

if [ ${#FILES[@]} -eq 0 ]; then
    exit 0
fi

for FILE in "${FILES[@]}"; do
    FILENAME=$(basename "${FILE}")
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Запуск клиринга: ${FILE}"
    
    TMP_OUT=$(mktemp)
    if python3 "${BASE_DIR}/scripts/process_bank_statement.py" "${FILE}" "${KEY}" > "${TMP_OUT}" 2>&1; then
        cat "${TMP_OUT}"
        TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
        mv "${FILE}" "${ARCHIVE_DIR}/${FILENAME}.${TIMESTAMP}.processed"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Файл успешно архивирован."
        
        # Если в выписке был произведен расчет со статусом PAID
        if grep -q "КАЗНАЧЕЙСКИЙ РАСЧЕТ УСПЕШЕН" "${TMP_OUT}"; then
            ACT_NAME=$(grep -o "Act=[^ ]*" "${TMP_OUT}" | head -n 1 | cut -d'=' -f2)
            ACT_FILE="${ACTS_DIR}/${ACT_NAME}"
            
            MSG="🏛 <b>ТЧ-20: Казначейский клиринг выписки</b>%0A"
            MSG="🏛 <b>ТЧ-20: Казначейский клиринг выписки</b>\n"
            MSG+="├ <b>Файл:</b> <code>${FILENAME}</code>\n"
            MSG+="├ <b>Статус:</b> Заказ закрыт (PAID)\n"
            MSG+="├ <b>Шлюзы:</b> Evidence + Provenance + Gold (OK)\n"
            MSG+="└ <b>Акт:</b> <code>${ACT_NAME}</code>"
            
            if [ -f "${ACT_FILE}" ]; then
                python3 "${NOTIFIER}" "${MSG}" "${ACT_FILE}" || true
            else
                python3 "${NOTIFIER}" "${MSG}" || true
            fi
        fi
        rm -f "${TMP_OUT}"
    else
        cat "${TMP_OUT}" >&2
        rm -f "${TMP_OUT}"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Ошибка обработки ${FILE}, оставлен в inbox." >&2
        
        ERR_MSG="⚠️ <b>ТЧ-20: Отказ клиринга банковской выписки</b>\n└ <b>Файл:</b> <code>${FILENAME}</code> требует ручной ревизии."
        python3 "${NOTIFIER}" "${ERR_MSG}" || true
    fi
done
