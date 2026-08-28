#!/data/data/com.termux/files/usr/bin/bash
set -e

KEY_FILE="/data/data/com.termux/files/home/.config/a18/backup.key"
DB_TARGET="/data/data/com.termux/files/home/billing.db"
TEMP_RESTORE="/data/data/com.termux/files/home/billing_restore_temp.db"

# 1. Поиск целевого зашифрованного файла
if [ -n "$1" ]; then
    ENC_FILE="$1"
else
    ENC_FILE=$(ls -t /data/data/com.termux/files/home/billing_backup_*.enc 2>/dev/null | head -n 1 || true)
fi

if [ -z "$ENC_FILE" ] || [ ! -f "$ENC_FILE" ]; then
    echo "❌ Ошибка: Зашифрованный файл бэкапа не найден."
    echo "Использование: ~/AntiVavilon/modules/billing/restore_db.sh [путь_к_файлу.enc]"
    exit 1
fi

echo "🔍 Найден бэкап: $ENC_FILE"
echo "🔐 Расшифровка через AES-256-CBC..."

# 2. Расшифровка во временный файл
openssl enc -d -aes-256-cbc -pbkdf2 \
  -in "$ENC_FILE" \
  -out "$TEMP_RESTORE" \
  -pass file:"$KEY_FILE"

# 3. Проверка целостности SQLite
INTEGRITY=$(sqlite3 "$TEMP_RESTORE" "PRAGMA integrity_check;")
if [ "$INTEGRITY" != "ok" ]; then
    echo "❌ Ошибка: Расшифрованная база повреждена (Integrity: $INTEGRITY). Отмена."
    rm -f "$TEMP_RESTORE"
    exit 1
fi

echo "✅ Проверка целостности пройдена (PRAGMA integrity_check: ok)."

# 4. Безопасная подмена рабочей базы и перезапуск службы
mv "$TEMP_RESTORE" "$DB_TARGET"
echo "🔄 Перезапуск службы a18-billing..."
sv restart a18-billing > /dev/null 2>&1 || true
sleep 1

echo "✨ База данных успешно восстановлена и активна:"
sqlite3 "$DB_TARGET" -box "SELECT user_id, balance, currency FROM accounts;"
