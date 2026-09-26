#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="${BASE_DIR}/backups/treasury"
TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
TARGET_ARCHIVE="${BACKUP_DIR}/tch20_treasury_snapshot_${TIMESTAMP}.tar.gz"
CHECKSUM_FILE="${TARGET_ARCHIVE}.sha256"

mkdir -p "${BACKUP_DIR}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Создание слепка казначейства TCH-20..."

# Горячий бэкап sqlite базы
TMP_SQLITE=$(mktemp)
sqlite3 "${BASE_DIR}/tch20_v2/data/tch20_ledger.db" ".backup '${TMP_SQLITE}'"

# Упаковка БД, актов и доверенных доказательств
tar -czf "${TARGET_ARCHIVE}" \
  -C "$(dirname "${TMP_SQLITE}")" "$(basename "${TMP_SQLITE}")" \
  -C "${BASE_DIR}" "tch20_v2/acts" "tch20_v2/evidence" "web/system_passport_a18.json"

rm -f "${TMP_SQLITE}"

# Пломбирование SHA-256
sha256sum "${TARGET_ARCHIVE}" > "${CHECKSUM_FILE}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Слепок создан: ${TARGET_ARCHIVE}"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] SHA-256 пломба: $(cat "${CHECKSUM_FILE}")"
