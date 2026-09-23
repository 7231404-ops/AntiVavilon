#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT DEFAULT 'PENDING',
    amount REAL DEFAULT 0,
    date DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reserve_fund (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total_reserve REAL DEFAULT 0,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO reserve_fund (total_reserve)
SELECT COALESCE(SUM(amount) * 0.10, 0) FROM orders WHERE status = 'PAID';
SQL
echo "✅ 10% от кассы успешно переведено в Фонд Автономного Развития"


exit 0
