#!/data/data/com.termux/files/usr/bin/bash
DATE_TAG=$(date +%Y%m%d)
TEMP_DB="/data/data/com.termux/files/home/billing_temp_${DATE_TAG}.db"
ENC_BACKUP="/data/data/com.termux/files/home/billing_backup_${DATE_TAG}.enc"
DB_SRC="/data/data/com.termux/files/home/billing.db"
KEY_FILE="/data/data/com.termux/files/home/.config/a18/backup.key"
ENV_FILE="/data/data/com.termux/files/home/.config/a18/bot.env"

if [ -f "$ENV_FILE" ]; then set -a; . "$ENV_FILE"; set +a; fi

TOKEN="${BOT_TOKEN:-"${BOT_TOKEN:-вставь}"
CHAT_ID="1853566764"

# 1. Консистентный снимок SQLite
sqlite3 "$DB_SRC" "VACUUM INTO '$TEMP_DB';"

# 2. Шифрование снимка по стандарту AES-256-CBC
if [ -f "$TEMP_DB" ] && [ -f "$KEY_FILE" ]; then
    openssl enc -aes-256-cbc -salt -pbkdf2 -in "$TEMP_DB" -out "$ENC_BACKUP" -pass file:"$KEY_FILE"
    rm -f "$TEMP_DB"
fi

# 3. Отправка зашифрованного архива в Telegram
if [ -f "$ENC_BACKUP" ]; then
    curl -s -F "chat_id=${CHAT_ID}" \
            -F "caption=🔐 *Зашифрованный ночной бэкап базы (AES-256)*%0AДата: ${DATE_TAG}" \
            -F "parse_mode=Markdown" \
            -F "document=@${ENC_BACKUP}" \
            "https://api.telegram.org/bot${TOKEN}/sendDocument" > /dev/null 2>&1
    rm -f "$ENC_BACKUP"
fi
