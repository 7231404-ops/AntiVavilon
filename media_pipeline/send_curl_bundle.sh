#!/bin/bash
set -e

VIDEO="$HOME/AntiVavilon/output/radio102_announcer_promo.mp4"
REPORT_SCRIPT="$HOME/AntiVavilon/morning_report.sh"

TOKEN="${1}"
CHAT_ID="${2}"

if [ -z "$TOKEN" ] || [ -z "$CHAT_ID" ]; then
    echo "Использование: $0 <BOT_TOKEN> <CHAT_ID>"
    exit 1
fi

if [ ! -f "$VIDEO" ]; then
    echo "[-] Файл $VIDEO не найден."
    exit 1
fi

echo "[1/2] Сбор отчёта ревизии..."
RAW_REPORT=$("$REPORT_SCRIPT")

CAPTION="${RAW_REPORT}

📻 Видеоряд: Осциллограф 432 Гц (3:2)
🎙 Озвучка: espeak + мастер-компрессор
#радио102 #ревизия #shorts"

# Обрезаем под лимит Telegram (1024 символа)
CAPTION_SHORT=$(echo "$CAPTION" | head -c 1020)

echo "[2/2] Передача видео (2.1 МБ) через curl без нагрузки на RAM..."
curl -s -S -X POST "https://api.telegram.org/bot${TOKEN}/sendVideo" \
     -F chat_id="${CHAT_ID}" \
     -F video="@${VIDEO}" \
     -F caption="${CAPTION_SHORT}" \
     -F supports_streaming=true \
     --connect-timeout 30 \
     --max-time 180

echo ""
echo "[УСПЕШНО] Пакет передан в сеть."
