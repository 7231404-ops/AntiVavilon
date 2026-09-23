#!/bin/bash
set -e

sqlite3 $HOME/AntiVavilon/a18_ledger.db << 'SQL'
ALTER TABLE self_learning_memory ADD COLUMN status TEXT DEFAULT 'RECORDED';
ALTER TABLE self_learning_memory ADD COLUMN evidence_payload TEXT DEFAULT NULL;
ALTER TABLE self_learning_memory ADD COLUMN proof_count INTEGER DEFAULT 1;

-- Обновляем стартовые записи до RECORDED
UPDATE self_learning_memory SET status = 'RECORDED' WHERE status IS NULL;
SQL

echo "✅ Схема self_learning_memory расширена (RECORDED / VERIFIED / LEARNED)"
