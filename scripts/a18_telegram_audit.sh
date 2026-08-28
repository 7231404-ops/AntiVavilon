#!/data/data/com.termux/files/usr/bin/bash

cd "$(dirname "$0")/.."

echo "================================"
echo " A18 TELEGRAM OWNERSHIP AUDIT"
echo "================================"

echo
echo "=== RUNNING PROCESSES ==="
ps -ef | grep -E "telegram_core|bot.py|a18_sales_bot|depo_bot|dispatcher" | grep -v grep || true


echo
echo "=== POLLING REFERENCES ==="
grep -RInE \
"start_polling|infinity_polling|bot.polling|getUpdates|get_updates" \
--include="*.py" \
--exclude-dir=.venv-core \
--exclude-dir=backups \
--exclude-dir=archive \
--exclude-dir=__pycache__ \
. || true


echo
echo "=== TOKEN REFERENCES ==="
grep -RInE \
"BOT_TOKEN|TELEGRAM_BOT_TOKEN|API_TOKEN" \
--include="*.py" \
--include=".env*" \
--exclude-dir=.venv-core \
--exclude-dir=backups \
--exclude-dir=archive \
. || true


echo
echo "=== REGISTRY ==="
cat config/telegram_registry.json

echo
echo "=== DONE ==="
