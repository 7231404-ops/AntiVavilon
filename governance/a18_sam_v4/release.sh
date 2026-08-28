#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail

BASE="$(cd "$(dirname "$0")" && pwd)"
STAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP_DIR="$BASE/backups"
BACKUP_FILE="$BACKUP_DIR/a18_sam_${STAMP}.tar.gz"

mkdir -p "$BACKUP_DIR"

cd "$BASE"

echo "========================================"
echo " A18.SAM RELEASE"
echo "========================================"

echo
echo "[0/4] Создание резервной копии..."

tar \
  --exclude="./backups" \
  -czf "$BACKUP_FILE" .

echo "[OK] Backup: $BACKUP_FILE"

FILES=(
  VERSION
  README.md
  A18_SAM_MANIFEST.json
  A18_SAM_CONSTITUTION.md
  A18_SAM_PROTOCOL.md
  A18_SAM_MODES.json
  install.sh
)

echo
echo "[1/4] Обновление SHA256SUMS..."

: > SHA256SUMS
for f in "${FILES[@]}"; do
    sha256sum "$f" >> SHA256SUMS
done

echo "[OK] SHA256SUMS обновлён."

echo
echo "[2/4] Проверка синтаксиса Python..."

python3 -m py_compile audit_a18_sam_v5.py

echo "[OK] Python syntax."

echo
echo "[3/4] Запуск аудита..."

python3 audit_a18_sam_v5.py "$BASE"

echo
echo "[4/4] Выпуск завершён."

echo
echo "STATUS: RELEASE PASSED"
