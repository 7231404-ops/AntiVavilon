#!/data/data/com.termux/files/usr/bin/bash

REPO_DIR="$HOME/AntiVavilon"
DB_PATH="$REPO_DIR/a18_docflow.db"
BKP_DIR="$REPO_DIR/backups"
mkdir -p "$BKP_DIR"

ENV_FILE="$REPO_DIR/.env"
BOT_TOKEN=$(grep -E '^(TELEGRAM_BOT_TOKEN|BOT_TOKEN)=' "$ENV_FILE" | head -n1 | cut -d'=' -f2 | tr -d '\r\n"' | tr -d "'")
ADMIN_ID=$(grep -E '^ADMIN_CHAT_ID=' "$ENV_FILE" | head -n1 | cut -d'=' -f2 | tr -d '\r\n"' | tr -d "'")
[ -z "$ADMIN_ID" ] && ADMIN_ID="1853566764"

TS=$(date '+%Y%m%d_%H%M%S')
SNAP_FILE="$BKP_DIR/a18_docflow_${TS}.db"
ARCHIVE_FILE="$BKP_DIR/a18_backup_${TS}.tar.gz"

# 1. Безопасный снимок SQLite
sqlite3 "$DB_PATH" ".backup '$SNAP_FILE'"

# 2. Архивация
tar -czf "$ARCHIVE_FILE" -C "$BKP_DIR" "$(basename "$SNAP_FILE")"
rm -f "$SNAP_FILE"

SHA256=$(sha256sum "$ARCHIVE_FILE" | awk '{print $1}')

# 3. Подпись с чистыми переносами строк
CAPTION=$(printf "📦 <b>[A18 Secure Backup]</b>\n⏰ Время: <code>%s</code>\n🔐 SHA-256: <code>%s...</code>\n📍 Узел: <b>Костанай / Тобыл</b>" "$(date '+%Y-%m-%d %H:%M:%S')" "${SHA256:0:16}")

# 4. Отправка документа
curl -s -F chat_id="$ADMIN_ID" \
     -F document=@"$ARCHIVE_FILE" \
     -F caption="$CAPTION" \
     -F parse_mode="HTML" \
     "https://api.telegram.org/bot${BOT_TOKEN}/sendDocument" > /dev/null

echo "[OK] Резервная копия $ARCHIVE_FILE отправлена в Telegram."
