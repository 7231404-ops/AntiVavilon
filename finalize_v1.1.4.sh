#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
MANIFEST="$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md"

echo "=== [1/2] Синхронизация временной метки в манифесте ==="
sed -i 's/\*\*Дата фиксации:\*\* .*/\*\*Дата фиксации:\*\* 2026-10-07 17:16:01 UTC+5/' "$MANIFEST"
grep -F '17:16:01' "$MANIFEST"

echo "=== [2/2] Санитарная очистка устаревших бэкапов ==="
# Удаляем нулевой битый снапшот
rm -f "$BASE_DIR/backups/treasury/tch20_treasury_snapshot_20260927_102051.tar.gz"
# Удаляем дублирующий неполный слепок v1.1.4 из treasury
rm -f "$BASE_DIR/backups/treasury/cold_vault_20261007_171230_v1.1.4_verified.tar.gz"

echo "Санитария завершена."
