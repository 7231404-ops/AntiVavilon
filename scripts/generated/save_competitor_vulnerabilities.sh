#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
INSERT INTO strategies (event, counter_strategy) 
VALUES ('Competitor Audit: 3 Vulnerabilities' , 'Zero CAC + 3-sec Auto-Response + Zero Overhead Infrastructure' );
SQL
echo "✅ Анализ уязвимостей конкурента зафиксирован в БД"


exit 0
