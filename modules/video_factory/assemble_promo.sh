#!/data/data/com.termux/files/usr/bin/bash

BASE_DIR="$HOME/AntiVavilon/modules/video_factory"
RADIO_MUSIC="$HOME/AntiVavilon/radio/music"

RAW_VIDEO="$1"
OUTPUT_NAME="$2"

if [ -z "$RAW_VIDEO" ] || [ ! -f "$RAW_VIDEO" ]; then
    echo "[ERROR] Исходный видеофайл не найден: $RAW_VIDEO"
    exit 1
fi

[ -z "$OUTPUT_NAME" ] && OUTPUT_NAME="A18_Promo_$(date +%Y%m%d_%H%M%S).mp4"

# Если передан только filename, сохраняем в output/
case "$OUTPUT_NAME" in
    /*) OUTPUT_FILE="$OUTPUT_NAME" ;;
    *)  OUTPUT_FILE="$BASE_DIR/output/$OUTPUT_NAME" ;;
esac

mkdir -p "$BASE_DIR/output"

echo "======================================================="
echo "        A18 VIDEO FACTORY :: СБОРКА РЕЛИЗА             "
echo "======================================================="
echo "[*] Исходное видео: $RAW_VIDEO"

# Аудиодорожка 432 Гц
AUDIO_TRACK="$RADIO_MUSIC/00_system_pips_top_hour_432hz.mp3"
if [ ! -f "$AUDIO_TRACK" ]; then
    AUDIO_TRACK="$RADIO_MUSIC/Test_Ambient_432Hz.mp3"
fi
echo "[*] Аудиоподложка: $(basename "$AUDIO_TRACK")"

# Определение длительности видеоряда
DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$RAW_VIDEO")
echo "[*] Длительность видеоряда: ${DURATION} сек"

# Сведение видео с аудиопотоком 432 Гц
ffmpeg -y -nostdin -i "$RAW_VIDEO" -stream_loop -1 -i "$AUDIO_TRACK" \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy \
  -c:a aac -b:a 192k -ar 44100 \
  -t "$DURATION" \
  -movflags +faststart \
  "$OUTPUT_FILE" 2>/dev/null

if [ $? -eq 0 ] && [ -s "$OUTPUT_FILE" ]; then
    SIZE=$(du -h "$OUTPUT_FILE" | awk '{print $1}')
    echo "[✓] Ролик успешно собран: $OUTPUT_FILE ($SIZE)"
    cp -f "$OUTPUT_FILE" ~/storage/shared/Download/ 2>/dev/null || true
    echo "[✓] Экземпляр выгружен в Downloads"
    exit 0
else
    echo "[ERROR] Ошибка сборки FFmpeg или итоговый файл пуст."
    exit 2
fi
