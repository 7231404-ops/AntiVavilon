#!/data/data/com.termux/files/usr/bin/bash
source ~/.bashrc

SERVICE_NAME="$1"
MESSAGE="🚨 *ВНИМАНИЕ: СБОЙ СЕРВИСА A18*
Узел: \`${SERVICE_NAME}\` упал или не отвечает.
Супервизор инициировал аварийный перезапуск."

curl -s -X POST "https://api.telegram.org/bot${TG_BOT_TOKEN}/sendMessage" \
    -d "chat_id=${TG_CHAT_ID}" \
    -d "text=${MESSAGE}" \
    -d "parse_mode=Markdown" > /dev/null 2>&1
