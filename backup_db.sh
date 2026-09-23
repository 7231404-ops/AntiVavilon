#!/bin/bash
BOT_TOKEN="***REMOVED_A18_OLD_1***"
CHAT_ID="1853566764"
DB_FILE="$HOME/AntiVavilon/a18_ledger.db"
BACKUP_FILE="$HOME/AntiVavilon/backup_$(date +%Y%m%d_%H%M%S).sqlite"

# Создаем дамп базы
sqlite3 "$DB_FILE" ".backup '$BACKUP_FILE'"

# Отправляем файл базы в Telegram
curl -s -F document=@"$BACKUP_FILE" "https://api.telegram.org/bot${BOT_TOKEN}/sendDocument?chat_id=${CHAT_ID}&caption=📦 Резервная копия реестра A18 ($(date +'%Y-%m-%d %H:%M'))" > /dev/null

# Удаляем временный файл бэкапа
rm -f "$BACKUP_FILE"
echo "Бэкап реестра сохранен и доставлен в Telegram!"
