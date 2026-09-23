#!/bin/bash
set -euo pipefail

ENV_FILE="$HOME/AntiVavilon/.control_channel.env"
[ -f "$ENV_FILE" ] && source "$ENV_FILE"

LEVEL="${1:-INFO}"
TITLE="${2:-AntiVavilon Notification}"
MESSAGE="${3:-No details provided}"
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

LOG_ENTRY="[$TIMESTAMP] [$LEVEL] $TITLE: $MESSAGE"
echo "$LOG_ENTRY" >> "$HOME/AntiVavilon/logs/alerts.log"

# Формирование текста для отправки
TEXT="🛡️ [AntiVavilon Node]
Уровень: $LEVEL
Событие: $TITLE
Время: $TIMESTAMP

$MESSAGE"

# Отправка через Telegram Bot API (если заданы токен и chat_id)
if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ]; then
    curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
        -d "chat_id=${TELEGRAM_CHAT_ID}" \
        -d "text=${TEXT}" >/dev/null 2>&1 || true
fi

# Отправка через Webhook (если задан)
if [ -n "${WEBHOOK_URL:-}" ]; then
    curl -s -X POST -H "Content-Type: application/json" \
        -d "{\"level\":\"$LEVEL\",\"title\":\"$TITLE\",\"message\":\"$MESSAGE\",\"timestamp\":\"$TIMESTAMP\"}" \
        "$WEBHOOK_URL" >/dev/null 2>&1 || true
fi
