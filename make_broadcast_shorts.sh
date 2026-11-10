#!/bin/bash
set -e

TEXT="${1:-Говорит узел Цитадель А18, город Костанай. Сводка актуальна. Контур связи стабилен.}"
MEDIA_DIR="$HOME/AntiVavilon/media"
mkdir -p "$MEDIA_DIR"

AUDIO_FILE="$MEDIA_DIR/voice_broadcast.mp3"
VIDEO_FILE="$HOME/AntiVavilon/broadcast_shorts.mp4"

echo "[*] Синтез дикторского голоса..."
edge-tts --voice "ru-RU-DmitryNeural" --text "$TEXT" --write-media "$AUDIO_FILE"

echo "[*] Рендеринг осциллографа в FFmpeg..."
ffmpeg -y -i "$AUDIO_FILE" \
  -filter_complex "[0:a]showwaves=s=720x1280:mode=line:colors=0x00ffcc:scale=lin[v]" \
  -map "[v]" -map 0:a \
  -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  "$VIDEO_FILE" >/dev/null 2>&1

echo "[+] Готово: $VIDEO_FILE"
