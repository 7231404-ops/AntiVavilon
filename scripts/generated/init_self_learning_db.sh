#!/bin/bash
set -e

sqlite3 $HOME/AntiVavilon/a18_ledger.db << 'SQL'
CREATE TABLE IF NOT EXISTS self_learning_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type TEXT,
    input_prompt TEXT,
    execution_result TEXT,
    success_score INTEGER,
    reflection_insight TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO self_learning_memory (task_type, input_prompt, execution_result, success_score, reflection_insight)
VALUES (
    'SQL Execution',
    'Escape single quotes in bash',
    'SUCCESS',
    10,
    'Использовать безопасное экранирование строк или Heredoc EOF'
);
SQL

echo "✅ Модуль долговременной памяти (Self-Learning Memory) запущен"
