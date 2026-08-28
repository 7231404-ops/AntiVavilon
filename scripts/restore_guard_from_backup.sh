#!/bin/bash
# Восстанавливает файлы authority из последнего бэкапа
BASE="$HOME/AntiVavilon"
BACKUP_DIR="$BASE/backups/guard_daily"
LATEST=$(ls -t "$BACKUP_DIR" 2>/dev/null | head -1)

if [ -z "$LATEST" ]; then
    echo "Нет доступных бэкапов"
    exit 1
fi

echo "Восстановление из $BACKUP_DIR/$LATEST"
cp "$BACKUP_DIR/$LATEST/canonical_writer_guard.jsonl" "$BASE/modules/a18_market_validation/authority/" 2>/dev/null
cp "$BACKUP_DIR/$LATEST/commercial_ledger.jsonl" "$BASE/data/market_validation/ledger/" 2>/dev/null
echo "Готово"
