#!/bin/bash
set -e
BACKUP_DIR="$HOME/AntiVavilon/backups"
mkdir -p "$BACKUP_DIR"
BACKUP_FILE="$BACKUP_DIR/a18_ledger_$(date +%Y%m%d_%H%M%S).db"
sqlite3 $HOME/AntiVavilon/a18_ledger.db ".backup '$BACKUP_FILE'"
echo "✅ Бэкап успешно создан: $BACKUP_FILE"
