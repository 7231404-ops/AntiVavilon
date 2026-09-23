#!/bin/bash
set -euo pipefail

DB="$HOME/AntiVavilon/a18_ledger.db"
BACKUP_DIR="$HOME/AntiVavilon/backups"
RECOVERY_LOG="$HOME/AntiVavilon/recovery.log"

echo "=== Аварийный контур восстановления AntiVavilon ==="

LATEST_BAK=$(find "$BACKUP_DIR" -name "*.db" -type f 2>/dev/null | sort -r | head -n 1 || true)

if [[ -z "$LATEST_BAK" ]]; then
    echo "❌ Резервных копий в $BACKUP_DIR не обнаружено!"
    exit 1
fi

echo "Найден снимок: $LATEST_BAK"
# Проверка совместимости схемы бэкапа
if ! sqlite3 "$LATEST_BAK" "SELECT 1 FROM sqlite_master WHERE type='table' AND name='learning_evidence';" | grep -q 1; then
    echo "❌ Снимок $LATEST_BAK имеет устаревшую схему (нет learning_evidence)!"
    exit 3
fi

# Создаем аварийный слепок текущего состояния перед откатом
if [[ -f "$DB" ]]; then
    cp "$DB" "$DB.corrupted.$(date +%s)"
fi

# Восстановление
cp "$LATEST_BAK" "$DB"
echo "Снимок развернут в $DB"

# Верификация целостности восстановленной цепи
if python3 "$HOME/AntiVavilon/scripts/verify_chain.py"; then
    echo "✅ Восстановление успешно: Hash-Chain подтверждена"
    sqlite3 "$DB" "INSERT INTO audit_log (event_type, target_id, actor, comment) VALUES ('DISASTER_RECOVERY', 0, 'disaster_recovery.sh', 'Restored from $LATEST_BAK');"
else
    echo "❌ Ошибка: Восстановленный снимок содержит поврежденную Hash-Chain!"
    exit 2
fi
