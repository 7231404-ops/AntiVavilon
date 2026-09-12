#!/data/data/com.termux/files/usr/bin/bash
ENV_FILE="/data/data/com.termux/files/home/.config/a18/bot.env"
if [ -f "$ENV_FILE" ]; then set -a; . "$ENV_FILE"; set +a; fi

TOKEN="${BOT_TOKEN:-"${BOT_TOKEN:-вставь}"
CHAT_ID="1853566764"

# Проверяем процент использования памяти Termux
USAGE=$(df /data/data/com.termux/files/usr | awk 'NR==2 {print $5}' | tr -d '%')

if [ "$USAGE" -gt 90 ]; then
    curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "text=🚨 *КРИТИЧЕСКОЕ ЗАПОЛНЕНИЕ ПАМЯТИ: ${USAGE}%!*%0AСрочно очистите логи или временные файлы в Termux во избежание сбоя базы данных." \
        -d "parse_mode=Markdown" > /dev/null 2>&1
fi
