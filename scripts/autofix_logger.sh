#!/bin/bash
# Запись опыта авто-фиксации в базу знаний self_learning_memory
SCRIPT_NAME=$(basename "$1")
STATUS="$2"
INSIGHT="$3"
SCORE="$4"

sqlite3 $HOME/AntiVavilon/a18_ledger.db << SQL
INSERT INTO self_learning_memory (task_type, input_prompt, execution_result, success_score, reflection_insight)
VALUES ('AutoFix Execution', '$SCRIPT_NAME', '$STATUS', ${SCORE:-0}, '$INSIGHT');
SQL
