#!/bin/bash
set -e
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---
sqlite3 /data/data/com.termux/files/home/AntiVavilon/a18_ledger.db 'INSERT INTO orders (status, amount, date) VALUES ("PAID", 15000, datetime("now"));' && echo 'Заказ на 15,000 KZT успешно проведен'

exit 0
