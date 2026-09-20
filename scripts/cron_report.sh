#!/data/data/com.termux/files/usr/bin/bash
DIR="$HOME/AntiVavilon"
ENV_FILE="$HOME/.control_channel.env"

if [ -f "$ENV_FILE" ]; then
    source "$ENV_FILE"
fi

if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$TELEGRAM_CHAT_ID" ] || [ "$TELEGRAM_BOT_TOKEN" == "ВАШ_ТОКЕН_БОТА" ]; then
    echo "[!] Ошибка: Не настроены TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID в ~/.control_channel.env"
    exit 1
fi

cd "$DIR" || exit 1

# Запуск пульта (с автоисцелением) и очистка спецсимволов
REPORT_RAW=$("$DIR/remote_status.sh")
REPORT_CLEAN=$(echo "$REPORT_RAW" | sed -r "s/\x1B\[([0-9]{1,2}(;[0-9]{1,2})?)?[mGK]//g")

# Формирование HTML-сообщения
MSG="<b>СУВЕРЕННЫЙ УЗЕЛ A18 // РАПОРТ</b>
<pre>
$REPORT_CLEAN
</pre>"

curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -d chat_id="${TELEGRAM_CHAT_ID}" \
    -d parse_mode="HTML" \
    -d text="${MSG}" > /dev/null 2>&1
