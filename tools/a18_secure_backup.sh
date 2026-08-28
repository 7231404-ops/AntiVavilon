#!/data/data/com.termux/files/usr/bin/bash
# A18 Encrypted Dual-Backup Engine (Telegram + Yandex S3)

HOME_DIR="/data/data/com.termux/files/home"
DB="$HOME_DIR/AntiVavilon/data/mustang_depot.db"
BACKUP_DIR="$HOME_DIR/AntiVavilon/backups"
STAMP="$(date +%Y%m%d_%H%M%S)"
RAW_BAK="$BACKUP_DIR/mustang_$STAMP.db"
ENC_BAK="$BACKUP_DIR/mustang_$STAMP.db.enc"

BUCKET_NAME="a18-backup-vault"
PASS="A18_SECRET_KEY_2026"

mkdir -p "$BACKUP_DIR"

# 1. Слепок SQLite
if [ -f "$DB" ]; then
    sqlite3 "$DB" ".backup '$RAW_BAK'" 2>/dev/null || cp "$DB" "$RAW_BAK"
else
    touch "$RAW_BAK"
fi

# 2. Шифрование AES-256
openssl enc -aes-256-cbc -salt -pbkdf2 -in "$RAW_BAK" -out "$ENC_BAK" -k "$PASS"
rm -f "$RAW_BAK"

# 3. Выгрузка в Yandex S3
if [ -f "$ENC_BAK" ]; then
    echo "Uploading backup to Yandex S3..."
    aws --endpoint-url=https://storage.yandexcloud.net s3 cp "$ENC_BAK" "s3://$BUCKET_NAME/mustang_$STAMP.db.enc"
    S3_STATUS=$?
else
    S3_STATUS=1
fi

if [ "$S3_STATUS" -eq 0 ]; then
    echo "✓ БЭКАП УСПЕШНО ЗАГРУЖЕН В YANDEX CLOUD S3!"
else
    echo "❌ ОШИБКА S3: Проверьте имя бакета BUCKET_NAME ('$BUCKET_NAME')"
fi

# Очистка локальных бэкапов старше 7 дней
find "$BACKUP_DIR" -name "*.enc" -mtime +7 -delete
