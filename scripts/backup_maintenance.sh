#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

DB1="$HOME/AntiVavilon/antivavilon.db"
DB2="$HOME/AntiVavilon/a18_ledger.db"

# 1. Проверка целостности SQLite
CHECK_1=$(sqlite3 "$DB1" "PRAGMA integrity_check;" 2>/dev/null)
CHECK_2=$(sqlite3 "$DB2" "PRAGMA integrity_check;" 2>/dev/null)

if [ "$CHECK_1" != "ok" ] || [ "$CHECK_2" != "ok" ]; then
  MSG="🚨 **AntiVavilon Critical Alert!**%0AОбнаружено повреждение SQLite базы данных!"
  curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
  exit 1
fi

# 2. Ротация: оставляем только 3 самых свежих архива
BACKUP_DIR="$HOME/AntiVavilon/backups"
if [ -d "$BACKUP_DIR" ]; then
  ls -1t "$BACKUP_DIR"/antivavilon_full_*.tar.gz 2>/dev/null | tail -n +4 | xargs rm -f 2>/dev/null
fi

echo "Maintenance Completed: Integrity OK, Backups Rotated."
exit 0
