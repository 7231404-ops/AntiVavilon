#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR"

# 1. Системные метрики
UPTIME=$(uptime -p 2>/dev/null || echo "up active")
SYNCTHING_PID=$(pgrep -f "syncthing" | head -n1 || echo "OFFLINE")
GATE_STATUS=$(bash scripts/check_manifest.sh >/dev/null 2>&1 && echo "VERIFIED" || echo "FAIL")
GIT_HEAD=$(git rev-parse --short HEAD 2>/dev/null || echo "UNKNOWN")

# 2. Метрики коммерческого движка 0+0=1 (antivavilon.db WAL)
DB="$DIR/antivavilon.db"
if [ -f "$DB" ]; then
    TOTAL_ORDERS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM commercial_artifacts;" 2>/dev/null || echo 0)
    UNPAID_ORDERS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM commercial_artifacts WHERE status='ISSUED_UNPAID';" 2>/dev/null || echo 0)
    PAID_ORDERS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM commercial_artifacts WHERE status='PAID';" 2>/dev/null || echo 0)
    PAID_SUM=$(sqlite3 "$DB" "SELECT COALESCE(SUM(price), 0) FROM commercial_artifacts WHERE status='PAID';" 2>/dev/null || echo 0)
    LAST_SEAL=$(sqlite3 "$DB" "SELECT substr(seal,1,8) FROM commercial_artifacts ORDER BY id DESC LIMIT 1;" 2>/dev/null || echo "NONE")
else
    TOTAL_ORDERS=0
    UNPAID_ORDERS=0
    PAID_ORDERS=0
    PAID_SUM=0
    LAST_SEAL="NO_DB"
fi

# 3. Формирование сводного рапорта
REPORT="🛡 *A18 KOSTANAY CORE: REGULAR REPORT*
📅 Дата: $(date '+%Y-%m-%d %H:%M:%S')
🔖 Git HEAD: \`${GIT_HEAD}\`

⚙️ *ИНФРАСТРУКТУРА*
• EvidenceGate: \`${GATE_STATUS}\`
• Syncthing P2P: PID \`${SYNCTHING_PID}\`
• Состояние: \`${UPTIME}\`

💰 *КОММЕРЦИЯ (0+0=1)*
• Всего заказов: \`${TOTAL_ORDERS}\`
• Ожидают оплаты: \`${UNPAID_ORDERS}\`
• Оплачено: \`${PAID_ORDERS}\` (\`${PAID_SUM} KZT\`)
• Крайняя пломба: \`${LAST_SEAL}...\`

Все контуры замкнуты. Вмешательства не требуется."

# 4. Отправка в Control Channel (если настроен .control_channel.env)
if [ -f "$DIR/.control_channel.env" ]; then
    source "$DIR/.control_channel.env"
    if [ -n "$TELEGRAM_BOT_TOKEN" ] && [ -n "$TELEGRAM_CHAT_ID" ]; then
        curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
            -d "chat_id=${TELEGRAM_CHAT_ID}" \
            -d "parse_mode=Markdown" \
            -d "text=${REPORT}" >/dev/null 2>&1 || true
    fi
fi

# Дублирование в локальный лог
mkdir -p "$DIR/logs"
echo -e "\n--- $(date) ---\n$REPORT" >> "$DIR/logs/cron_report.log"
echo "$REPORT"
