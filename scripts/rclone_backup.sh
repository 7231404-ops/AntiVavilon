#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"

sleep $((RANDOM % 300))

BACKUP_DIR="$HOME/AntiVavilon/backups"
DATE=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="antivavilon_full_${DATE}.tar.gz"

mkdir -p "$BACKUP_DIR"

tar --exclude=".control_channel.env" --exclude="admin_chat.id" --exclude="*.lock" -czf "$BACKUP_DIR/$ARCHIVE_NAME" \
  -C "$HOME" \
  AntiVavilon/a18_ledger.db \
  AntiVavilon/antivavilon.db \
  AntiVavilon/data/mustang_depot.db \
  AntiVavilon/gold_evidence.json \
  AntiVavilon/scripts \
  2>/dev/null

# Отправка архива напрямую в Telegram
curl -s -F chat_id="${CHAT_ID}" \
  -F document=@"$BACKUP_DIR/$ARCHIVE_NAME" \
  -F caption="📦 **AntiVavilon Nightly Backup** [${DATE}]" \
  "https://api.telegram.org/bot${BOT_TOKEN}/sendDocument" > /dev/null

# Чистка локальных копий (оставляем только за последние 2 дня)
find "$BACKUP_DIR" -name "antivavilon_full_*.tar.gz" -mtime +2 -delete

exit 0
