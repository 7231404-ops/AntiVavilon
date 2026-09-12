#!/data/data/com.termux/files/usr/bin/bash
REPORT_OUT=$(/data/data/com.termux/files/home/AntiVavilon/modules/billing/report.sh)
ENV_FILE="/data/data/com.termux/files/home/.config/a18/bot.env"

if [ -f "$ENV_FILE" ]; then
    set -a
    . "$ENV_FILE"
    set +a
fi

TOKEN="${BOT_TOKEN:-"${BOT_TOKEN:-вставь}"
CHAT_ID="1853566764"

MSG="📋 *АВТОМАТИЧЕСКИЙ ОТЧЕТ (3 РАЗА В ДЕНЬ)*%0A\`\`\`%0A${REPORT_OUT}%0A\`\`\`"

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
    -d "chat_id=${CHAT_ID}" \
    -d "text=${MSG}" \
    -d "parse_mode=Markdown" > /dev/null 2>&1
