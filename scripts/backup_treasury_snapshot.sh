#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="${BASE_DIR}/backups/treasury"
TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
TARGET_ARCHIVE="${BACKUP_DIR}/tch20_treasury_snapshot_${TIMESTAMP}.tar.gz"
CHECKSUM_FILE="${TARGET_ARCHIVE}.sha256"

mkdir -p "${BACKUP_DIR}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Создание целостного суверенного слепка TCH-20..."

# Временная директория для горячих бэкапов БД
TMP_DUMP_DIR=$(mktemp -d)

# 1. Горячий бэкап генеральной казны
if [ -f "${BASE_DIR}/tch20_v2/data/tch20_ledger.db" ]; then
  sqlite3 "${BASE_DIR}/tch20_v2/data/tch20_ledger.db" ".backup '${TMP_DUMP_DIR}/tch20_ledger.db'"
fi

# 2. Горячий бэкап оперативной базы СТО
if [ -f "${BASE_DIR}/orders.db" ]; then
  sqlite3 "${BASE_DIR}/orders.db" ".backup '${TMP_DUMP_DIR}/orders.db'"
fi

# 3. Упаковка баз, закрывающих актов и доказательств
tar -czf "${TARGET_ARCHIVE}" \
  -C "${TMP_DUMP_DIR}" . \
  -C "${BASE_DIR}" "docs" "tch20_v2/evidence" 2>/dev/null || \
tar -czf "${TARGET_ARCHIVE}" \
  -C "${TMP_DUMP_DIR}" . \
  -C "${BASE_DIR}" "docs"

rm -rf "${TMP_DUMP_DIR}"

# 4. Пломбирование SHA-256
sha256sum "${TARGET_ARCHIVE}" > "${CHECKSUM_FILE}"

# 5. Ротация старых архивов (храним последние 10 слепков)
ls -1t "${BACKUP_DIR}"/tch20_treasury_snapshot_*.tar.gz 2>/dev/null | tail -n +11 | xargs -r rm -f
ls -1t "${BACKUP_DIR}"/tch20_treasury_snapshot_*.tar.gz.sha256 2>/dev/null | tail -n +11 | xargs -r rm -f

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Слепок успешно зафиксирован: ${TARGET_ARCHIVE}"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] SHA-256: $(cat "${CHECKSUM_FILE}")"
