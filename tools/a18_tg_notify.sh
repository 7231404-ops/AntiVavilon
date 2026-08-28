#!/data/data/com.termux/files/usr/bin/bash

BOT_TOKEN="cat .env
"
CHAT_ID="1853566764"
MESSAGE="$1"

if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "parse_mode=HTML" \
        -d "text=${MESSAGE}" >/dev/null 2>&1
fi
