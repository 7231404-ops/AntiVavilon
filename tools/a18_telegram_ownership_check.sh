#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"

echo "=== A18 TELEGRAM OWNERSHIP CHECK ==="
echo

echo "[1] ACTIVE POLLING REFERENCES"

grep -RInE "start_polling|infinity_polling|bot\.polling|getUpdates|get_updates" \
"$ROOT" \
--include="*.py" \
--exclude-dir=.git \
--exclude-dir=.venv-core \
--exclude-dir=backups \
--exclude-dir=archive \
2>/dev/null

echo
echo "[2] RUNNING TELEGRAM PROCESSES"

ps -ef | grep -iE "telegram_core|telebot|dispatcher|bot.py|main_bot" \
| grep -v grep || true

echo
echo "[3] CANONICAL OWNER"

echo "telegram_core.py"

echo
echo "=== END ==="
