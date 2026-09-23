#!/bin/bash
set -euo pipefail

sqlite3 $HOME/AntiVavilon/a18_ledger.db << 'SQL'
-- 1. Таблица Аудита действий и изменений
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,       -- e.g. STATUS_OVERRIDE, GATE_PASS, CHAIN_CHECK
    target_id INTEGER,
    actor TEXT NOT NULL,            -- e.g. learning_gate.py, human_override
    old_value TEXT,
    new_value TEXT,
    comment TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. Добавление Hash-Chain полей в learning_evidence
ALTER TABLE learning_evidence ADD COLUMN prev_hash TEXT DEFAULT 'GENESIS';
ALTER TABLE learning_evidence ADD COLUMN chain_hash TEXT DEFAULT NULL;
SQL

echo "✅ Таблица audit_log и Hash-Chain поля успешно добавлены в a18_ledger.db"
