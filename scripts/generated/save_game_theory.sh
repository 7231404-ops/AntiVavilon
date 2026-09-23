#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
CREATE TABLE IF NOT EXISTS strategies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event TEXT,
    counter_strategy TEXT,
    status TEXT DEFAULT "ACTIVE",
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO strategies (event, counter_strategy) 
VALUES ('Dumping -30%' , 'Unbundling + Value Add: Сохранение цены 100%, добавление автоматизированных бонусов' );
SQL
echo "✅ Контр-стратегия успешно записана в a18_ledger.db"


exit 0
