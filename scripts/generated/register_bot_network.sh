#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
CREATE TABLE IF NOT EXISTS bot_network (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bot_name TEXT UNIQUE,
    role TEXT,
    status TEXT DEFAULT 'ACTIVE'
);

INSERT OR IGNORE INTO bot_network (bot_name, role) VALUES 
('@A18_SYSTEMS_bot', 'Core Master'),
('@A18SalesBot', 'Sales Engine'),
('@a18_sheriff_bot', 'Security Guard'),
('@av_node1_control_bot', 'HW Control');
SQL
echo "✅ Сеть ботов зарегистрирована в системном реестре"


exit 0
