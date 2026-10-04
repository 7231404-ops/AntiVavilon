#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
CONFIG_FILE="${BASE_DIR}/tch20_v2/config/node.env"

if [ ! -r "${CONFIG_FILE}" ]; then
    echo "[CRITICAL] Config file ${CONFIG_FILE} not readable or missing!" >&2
    exit 1
fi

# shellcheck source=/dev/null
source "${CONFIG_FILE}"

if [ -z "${TELEGRAM_BOT_TOKEN:-}" ] || [ -z "${SHERIFF_CHAT_ID:-}" ]; then
    echo "[CRITICAL] Credentials empty in ${CONFIG_FILE}!" >&2
    exit 1
fi

# 1. Текстовая телеметрия
PULSE_OUTPUT=$(python3 "${BASE_DIR}/scripts/sheriff_pulse.py")
FORMATTED_MSG="<pre>${PULSE_OUTPUT}</pre>"

RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${SHERIFF_CHAT_ID}" \
    --data-urlencode "text=${FORMATTED_MSG}" \
    --data-urlencode "parse_mode=HTML")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -ne 200 ]; then
    echo "[ERROR] Telegram text delivery failed: HTTP ${HTTP_CODE}: ${BODY}" >&2
    exit 1
fi
echo "[+] Pulse text report delivered."

# 2. Голосовое сообщение в Telegram
if [ "${VOICE_TG:-0}" = "1" ]; then
    python3 "${BASE_DIR}/scripts/voice_pulse_tg.py"
fi

# 3. Локальная озвучка в динамик телефона
if [ "${VOICE_LOCAL:-0}" = "1" ]; then
    bash "${BASE_DIR}/scripts/voice_pulse_local.sh" >/dev/null 2>&1 || true
fi
