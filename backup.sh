#!/data/data/com.termux/files/usr/bin/bash
BACKUP_DIR="$HOME/AntiVavilon/backups"
mkdir -p "$BACKUP_DIR"
TAG=$(date "+%Y%m%d_%H%M%S")
ARCHIVE="$BACKUP_DIR/backup_db_$TAG.tar.gz"

tar -czf "$ARCHIVE" -C "$HOME/AntiVavilon" a18_docflow.db omnipost.db 2>/dev/null
echo "✅ Резервная копия создана: $ARCHIVE"
# Хранить последние 7 копий, старые удалять
ls -t "$BACKUP_DIR"/backup_db_*.tar.gz | tail -n +8 | xargs -r rm --
