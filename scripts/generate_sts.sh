#!/data/data/com.termux/files/usr/bin/sh

if [ -z "$1" ]; then
    echo "Использование: ./generate_sts.sh <путь_к_аудио.mp3> [output_name.mp3]"
    exit 1
fi

INPUT_FILE="$1"
OUTPUT_NAME="${2:-jingle_sts_$(date +%s).mp3}"
OUTPUT_PATH="$HOME/AntiVavilon/media/radio/jingles/$OUTPUT_NAME"
TEMP_RESP="$TMPDIR/eleven_resp.tmp"

# Загружаем ключи из vault, если переменная не задана в сессии
if [ -z "$ELEVENLABS_API_KEY" ] && [ -f "$HOME/.a18_vault/keys.env" ]; then
    . "$HOME/.a18_vault/keys.env"
fi

VOICE_ID="OTMqA7lryJHXgAnPIQYt" # Crazy Eddie

if [ -z "$ELEVENLABS_API_KEY" ] || [ "$ELEVENLABS_API_KEY" = "sk_..." ]; then
    echo "[!] Ошибка: Не задан валидный ELEVENLABS_API_KEY."
    exit 1
fi

echo "[*] Отправка в ElevenLabs STS..."

HTTP_CODE=$(curl -s -w "%{http_code}" -X POST "https://api.elevenlabs.io/v1/speech-to-speech/${VOICE_ID}" \
     -H "xi-api-key: ${ELEVENLABS_API_KEY}" \
     -F "audio=@${INPUT_FILE};type=audio/mpeg" \
     -F "model_id=eleven_multilingual_sts_v2" \
     -F "voice_settings={\"stability\":0.5, \"similarity_boost\":0.75}" \
     --output "${TEMP_RESP}")

if [ "$HTTP_CODE" = "200" ]; then
    mv "${TEMP_RESP}" "${OUTPUT_PATH}"
    echo "[+] Успешно! Файл сохранён: ${OUTPUT_PATH}"
    ls -lh "${OUTPUT_PATH}"
else
    echo "[-] Ошибка ElevenLabs API (HTTP $HTTP_CODE):"
    cat "${TEMP_RESP}"
    rm -f "${TEMP_RESP}"
    exit 1
fi
