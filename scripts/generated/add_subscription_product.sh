#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---

sqlite3 $HOME/AntiVavilon/a18_ledger.db << "SQL"
INSERT INTO products (name, price, status) 
VALUES ('Подписка на Telegram-бота (1 мес)', 5000.0, 'ACTIVE');
SQL
echo "✅ Подписочный продукт (5 000 KZT/мес) зафиксирован в products"


exit 0
