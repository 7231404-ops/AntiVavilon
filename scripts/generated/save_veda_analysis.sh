#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
CREATE TABLE IF NOT EXISTS semantic_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT, 
    term TEXT, 
    analysis TEXT, 
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO semantic_audit (term, analysis) 
VALUES ('ВѢДА', 'Синтез: Вѣди-Добро-Азъ сопоставлены со ст. 1 ГК РК (Свобода воли, добросовестность, защита собственности).' );
SQL
echo "✅ Запись анализа 'ВѢДА' успешно зафиксирована в a18_ledger.db"


exit 0
