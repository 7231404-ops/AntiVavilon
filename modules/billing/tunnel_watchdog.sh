#!/data/data/com.termux/files/usr/bin/bash
ENV_FILE="/data/data/com.termux/files/home/.config/a18/bot.env"
if [ -f "$ENV_FILE" ]; then set -a; . "$ENV_FILE"; set +a; fi

TOKEN="${BOT_TOKEN:-"${BOT_TOKEN:-вставь}"
CHAT_ID="1853566764"

# Проверка локального API
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:9000/api/v1/health --max-time 3)

if [ "$HTTP_CODE" != "200" ]; then
    sv restart a18-billing
    curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "text=🛠 *Авто-восстановление:* API завис (код $HTTP_CODE). Сервис a18-billing был перезапущен автоматически." \
        -d "parse_mode=Markdown" > /dev/null 2>&1
fi
