#!/bin/sh
set -e

BASE_DIR="$HOME/AntiVavilon"
VIDEO_FILE="${1:-$BASE_DIR/media/oscilloscope_shorts_0_plus_0_eq_1.mp4}"

if [ ! -f "$VIDEO_FILE" ]; then
    echo "[ERR] Файл $VIDEO_FILE не найден"
    exit 1
fi

# Извлечение токена и Chat ID без тяжелых импортов
TOKEN="REDACTED_TG_TOKEN"
CHAT_ID=$(grep -E 'ADMIN_CHAT_ID|CHAT_ID' "$BASE_DIR/remote_bot.py" | head -n1 | cut -d'"' -f2 || true)

if [ -z "$CHAT_ID" ] && [ -f "$BASE_DIR/data/last_chat_id.txt" ]; then
    CHAT_ID=$(cat "$BASE_DIR/data/last_chat_id.txt" | tr -d '\r\n')
fi

if [ -z "$TOKEN" ] || [ -z "$CHAT_ID" ]; then
    echo "[ERR] Токен или Chat ID не найдены в конфигурации"
    exit 1
fi

CAPTION="⚡ <b>РЕЗОНАНС ФОРМЫ И ЧАСТОТЫ // 0 + 0 = 1</b>

• Несущая частота: 432 Hz
• Торсионный осциллографический контур
• Узел: AntiVavilon Sovereign Gate"

echo "[INFO] Отправка видео $VIDEO_FILE потоком через curl..."

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendVideo" \
  -F "chat_id=${CHAT_ID}" \
  -F "video=@${VIDEO_FILE}" \
  -F "caption=${CAPTION}" \
  -F "parse_mode=HTML" | grep -q '"ok":true' && echo "[OK] Видео доставлено в Telegram!" || echo "[FAIL] Ошибка отправки"
