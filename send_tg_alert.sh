#!/bin/bash

# Укажите ваш Bot Token и Chat ID для алертов
BOT_TOKEN="***REMOVED_A18_OLD_1***"
CHAT_ID="1853566764"

MESSAGE="$1"

if [ -n "$MESSAGE" ] && [ "$BOT_TOKEN" != "ВАШ_TELEGRAM_BOT_TOKEN" ]; then
    curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "text=${MESSAGE}" \
        -d "parse_mode=HTML" > /dev/null
fi
