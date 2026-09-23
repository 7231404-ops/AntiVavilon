#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="$HOME/AntiVavilon/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="antivavilon_cluster_${TIMESTAMP}.tar.gz"

mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"

# 1. Pre-flight integrity check
sqlite3 "$HOME/AntiVavilon/a18_ledger.db" "PRAGMA integrity_check;" | grep -q "^ok$" \
  || { echo "[FATAL] a18_ledger.db повреждена, backup отменен"; exit 1; }

sqlite3 "$HOME/AntiVavilon/antivavilon.db" "PRAGMA integrity_check;" | grep -q "^ok$" \
  || { echo "[FATAL] antivavilon.db повреждена, backup отменен"; exit 1; }

# 2. Проверка целостности hash-chain (если скрипт существует)
if [ -f "$HOME/AntiVavilon/scripts/verify_chain.py" ]; then
    python3 "$HOME/AntiVavilon/scripts/verify_chain.py" >/dev/null 2>&1 \
      || { echo "[FATAL] hash-chain повреждена, backup отменен"; exit 1; }
fi

# 3. Горячие дампы SQLite
sqlite3 "$HOME/AntiVavilon/antivavilon.db" ".backup '$BACKUP_DIR/antivavilon_${TIMESTAMP}.db'"
sqlite3 "$HOME/AntiVavilon/a18_ledger.db" ".backup '$BACKUP_DIR/a18_ledger_${TIMESTAMP}.db'"

# 4. Экспорт метаданных hash-chain (без дублирования audit_log)
sqlite3 "$HOME/AntiVavilon/a18_ledger.db" ".dump chain_meta learning_evidence" > "$BACKUP_DIR/chain_meta_${TIMESTAMP}.sql"

# 5. Идентификатор админ-канала
[ -f "$HOME/AntiVavilon/admin_chat.id" ] && cp "$HOME/AntiVavilon/admin_chat.id" "$BACKUP_DIR/admin_chat.id" || true

# 6. Атомарная упаковка и очистка
tar -czf "$BACKUP_DIR/$ARCHIVE_NAME" -C "$BACKUP_DIR" \
    "antivavilon_${TIMESTAMP}.db" \
    "a18_ledger_${TIMESTAMP}.db" \
    "chain_meta_${TIMESTAMP}.sql" \
    $( [ -f "$BACKUP_DIR/admin_chat.id" ] && echo "admin_chat.id" ) && \
rm -f "$BACKUP_DIR/antivavilon_${TIMESTAMP}.db" \
      "$BACKUP_DIR/a18_ledger_${TIMESTAMP}.db" \
      "$BACKUP_DIR/chain_meta_${TIMESTAMP}.sql" \
      "$BACKUP_DIR/admin_chat.id"

# 7. Ротация старше 14 дней с логированием удалений
find "$BACKUP_DIR" -maxdepth 1 -name "antivavilon_cluster_*.tar.gz" -mtime +14 -print -delete 2>/dev/null || true

echo "[OK] Кластерный архив верифицирован и создан: $ARCHIVE_NAME"
ls -lh "$BACKUP_DIR/$ARCHIVE_NAME"

# 8. Ротация лога ошибок синхронизации
if [ -s "$HOME/AntiVavilon/logs/sync_errors.log" ]; then
    mv "$HOME/AntiVavilon/logs/sync_errors.log" "$HOME/AntiVavilon/logs/sync_errors.log.$(date +%Y%m%d_%H%M%S)"
fi
