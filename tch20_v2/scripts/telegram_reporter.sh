#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

LABEL="${1:-ПЛАНОВЫЙ СРЕЗ}"
ROOT_DIR="/data/data/com.termux/files/home/AntiVavilon"
BASE_DIR="${ROOT_DIR}/tch20_v2"
LEDGER_DB="${BASE_DIR}/data/tch20_ledger.db"
RETAIL_DB="${ROOT_DIR}/antivavilon.db"
BACKUP_DIR="${ROOT_DIR}/backups/treasury"

ENV_FILE="${ROOT_DIR}/.env"
if [[ -f "$ENV_FILE" ]]; then
    source "$ENV_FILE"
fi

BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-${BOT_TOKEN:-***REMOVED_A18_OLD_3***}}"
CHAT_ID="${CHAT_ID:-1853566764}"

INTEGRITY=$(sqlite3 "$LEDGER_DB" "PRAGMA integrity_check;" 2>/dev/null || echo "FAIL")
FK_CHECK=$(sqlite3 "$LEDGER_DB" "PRAGMA foreign_key_check;" 2>/dev/null || echo "FAIL")

B2B_PAID=$(sqlite3 "$LEDGER_DB" "SELECT count(*) FROM orders WHERE stage = 'PAID';" 2>/dev/null || echo "0")
B2B_SUM=$(sqlite3 "$LEDGER_DB" "SELECT CAST(coalesce(sum(amount_kzt), 0) AS INTEGER) FROM orders WHERE stage = 'PAID';" 2>/dev/null || echo "0")
TOTAL_ACTS=$(sqlite3 "$LEDGER_DB" "SELECT count(*) FROM closing_acts;" 2>/dev/null || echo "0")
LAST_ACT=$(sqlite3 "$LEDGER_DB" "SELECT act_number FROM closing_acts ORDER BY rowid DESC LIMIT 1;" 2>/dev/null || echo "НЕТ")

if [[ -f "$RETAIL_DB" ]]; then
    RETAIL_PAID=$(sqlite3 "$RETAIL_DB" "SELECT count(*) FROM commercial_artifacts WHERE status = 'PAID';" 2>/dev/null || echo "0")
    RETAIL_SUM=$(sqlite3 "$RETAIL_DB" "SELECT CAST(coalesce(sum(price), 0) AS INTEGER) FROM commercial_artifacts WHERE status = 'PAID';" 2>/dev/null || echo "0")
else
    RETAIL_PAID="0"
    RETAIL_SUM="0"
fi

TOTAL_SUM=$((B2B_SUM + RETAIL_SUM))

fmt_num() {
    printf "%'d" "$1" 2>/dev/null || echo "$1"
}

FMT_B2B=$(fmt_num "$B2B_SUM")
FMT_RETAIL=$(fmt_num "$RETAIL_SUM")
FMT_TOTAL=$(fmt_num "$TOTAL_SUM")

LATEST_BACKUP=$(ls -1t "$BACKUP_DIR"/*.sha256 2>/dev/null | head -n1 || true)
if [[ -n "$LATEST_BACKUP" ]]; then
    BACKUP_HASH=$(awk '{print $1}' "$LATEST_BACKUP" 2>/dev/null || echo "НЕТ")
    BACKUP_NAME=$(basename "$LATEST_BACKUP" .sha256)
    SHORT_HASH="${BACKUP_HASH:0:16}...${BACKUP_HASH: -8}"
else
    BACKUP_HASH="НЕТ СЛЕПКА"
    BACKUP_NAME="—"
    SHORT_HASH="НЕТ СЛЕПКА"
fi

INBOX_COUNT=$(ls -1 "$BASE_DIR/var/inbox" 2>/dev/null | wc -l | tr -d ' ')
ARCHIVE_COUNT=$(ls -1 "$BASE_DIR/var/archive" 2>/dev/null | wc -l | tr -d ' ')
BATTERY_INFO=$(termux-battery-status 2>/dev/null | grep -E '"percentage"|"status"' | tr -d '", ' | tr '\n' ' ' || echo "N/A")
CRON_STATUS=$(pgrep -fl crond >/dev/null && echo "ONLINE (PID $(pgrep crond | head -n1))" || echo "OFFLINE")
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

MSG="📊 <b>СУВЕРЕННЫЙ ДОКЛАД ТЧ-20: ${LABEL}</b>
⏱ <code>${TIMESTAMP}</code>

⚙️ <b>Инфраструктура:</b>
• crond: <code>${CRON_STATUS}</code>
• Батарея: <code>${BATTERY_INFO}</code>
• Inbox: <code>${INBOX_COUNT}</code> | Архив: <code>${ARCHIVE_COUNT}</code>

🛡 <b>Целостность (Zero-Trust):</b>
• Integrity: <code>${INTEGRITY}</code>
• Foreign keys: <code>${FK_CHECK:-OK}</code>

💰 <b>Казна (Суверенный баланс):</b>
• B2B (ledger): <code>${B2B_PAID}</code> ордеров → <b>${FMT_B2B} ₸</b>
• Retail: <code>${RETAIL_PAID}</code> ордеров → <b>${FMT_RETAIL} ₸</b>
• <b>ИТОГО КАЗНА: ${FMT_TOTAL} ₸</b>

📋 <b>Акты и пломбирование:</b>
• Выпущено актов: <code>${TOTAL_ACTS}</code> | Крайний: <code>${LAST_ACT}</code>
• Слепок: <code>${BACKUP_NAME}</code>
• SHA-256: <code>${SHORT_HASH}</code>"

RESPONSE=$(curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage"     -d "chat_id=${CHAT_ID}"     -d "parse_mode=HTML"     --data-urlencode "text=${MSG}")

if echo "$RESPONSE" | grep -q '"ok":true'; then
    echo "[$(date '+%H:%M:%S')] Доклад '${LABEL}' успешно доставлен в Telegram (чат ${CHAT_ID})."
else
    echo "[ERROR] Ошибка отправки Telegram API: $RESPONSE"
    exit 1
fi
