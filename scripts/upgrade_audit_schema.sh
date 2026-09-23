#!/bin/bash
set -euo pipefail

DB="$HOME/AntiVavilon/a18_ledger.db"

echo "→ Обновляю схему (безопасно)..."

# Проверяем и добавляем prev_hash
if ! sqlite3 "$DB" "PRAGMA table_info(learning_evidence);" | grep -q "|prev_hash|"; then
    echo "  + Добавляю prev_hash"
    sqlite3 "$DB" "ALTER TABLE learning_evidence ADD COLUMN prev_hash TEXT;"
else
    echo "  ✓ prev_hash уже есть"
fi

# Проверяем и добавляем chain_hash
if ! sqlite3 "$DB" "PRAGMA table_info(learning_evidence);" | grep -q "|chain_hash|"; then
    echo "  + Добавляю chain_hash"
    sqlite3 "$DB" "ALTER TABLE learning_evidence ADD COLUMN chain_hash TEXT;"
else
    echo "  ✓ chain_hash уже есть"
fi

# Создаём audit_log
sqlite3 "$DB" "CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    target_id INTEGER,
    actor TEXT,
    old_value TEXT,
    new_value TEXT,
    comment TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);"

# Индексы
sqlite3 "$DB" "CREATE INDEX IF NOT EXISTS idx_learning_evidence_fingerprint ON learning_evidence(fingerprint);"
sqlite3 "$DB" "CREATE INDEX IF NOT EXISTS idx_learning_evidence_chain ON learning_evidence(chain_hash);"
sqlite3 "$DB" "CREATE INDEX IF NOT EXISTS idx_audit_log_target ON audit_log(target_id);"

echo
echo "✅ Схема готова"
echo
echo "Колонки:"
sqlite3 "$DB" "PRAGMA table_info(learning_evidence);" | grep -E "prev_hash|chain_hash"
echo
echo "Таблицы:"
sqlite3 "$DB" ".tables"
