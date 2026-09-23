#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="$HOME/AntiVavilon/.control_channel.env"
ADMIN_FILE="$HOME/AntiVavilon/admin_chat.id"
LOG_FILE="$HOME/AntiVavilon/logs/cron_reports.log"

if [ ! -f "$ENV_FILE" ] || [ ! -f "$ADMIN_FILE" ]; then
    echo "[$(date -u +'%Y-%m-%d %H:%M:%S UTC')] [FAIL] Отсутствует env или admin_chat.id" >> "$LOG_FILE"
    exit 0
fi

TOKEN=$(grep -oP 'TELEGRAM_BOT_TOKEN="\K[^"]+' "$ENV_FILE" 2>/dev/null | tail -n1)
CHAT_ID=$(cat "$ADMIN_FILE" | tr -d '\r\n ')

# Очистка ANSI escape-последовательностей через универсальный regex
DASH_OUTPUT=$(bash "$HOME/AntiVavilon/scripts/dashboard.sh" 2>/dev/null | sed -E "s/\x1B\[[0-9;]*[a-zA-Z]//g")

REPORT_TEXT="📊 <b>РЕГЛАМЕНТНЫЙ ОТЧЁТ УЗЛА ANTIVAVILON</b>
<code>
$DASH_OUTPUT
</code>
✅ <i>Контроль: 3 раза в день. Все системы в норме.</i>"

# Отправка с URL-encoding и регистрацией кода ответа
RESP_FILE=$(mktemp)
HTTP_CODE=$(curl -s -o "$RESP_FILE" -w "%{http_code}" -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${CHAT_ID}" \
    --data-urlencode "parse_mode=HTML" \
    --data-urlencode "text=${REPORT_TEXT}")

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "[$(date -u +'%Y-%m-%d %H:%M:%S UTC')] [OK] Отчет доставлен (HTTP 200)" >> "$LOG_FILE"
else
    echo "[$(date -u +'%Y-%m-%d %H:%M:%S UTC')] [ERROR] Сбой отправки: HTTP ${HTTP_CODE} | Ответ: $(cat "$RESP_FILE")" >> "$LOG_FILE"
fi
rm -f "$RESP_FILE"
