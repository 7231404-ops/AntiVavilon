#!/bin/bash
BASE_DIR=~/AntiVavilon/music
PLAYLIST=~/AntiVavilon/playlist.txt

# 1. Формируем единый список воспроизведения
rm -f "$PLAYLIST"
find "$BASE_DIR/tracks" "$BASE_DIR/jingles" -type f \( -name "*.mp3" -o -name "*.wav" \) | sort -R | while read -r line; do
    echo "file '$line'" >> "$PLAYLIST"
done

# 2. Убиваем старые серверы потока
pkill -9 -f "radio_streamer.py"
pkill -9 -f "ffmpeg -re"

# 3. Запускаем вещатель на порту 8767 через чистый FFmpeg MP3-поток
ffmpeg -re -f concat -safe 0 -stream_loop -1 -i "$PLAYLIST" \
  -c:a libmp3lame -b:a 128k -ar 44100 -ac 2 \
  -f mp3 -content_type audio/mpeg \
  -listen 1 http://0.0.0.0:8767/stream > /dev/null 2>&1 &

echo "✅ Бесшовный бесконечный радиовещатель FFmpeg запущен на :8767/stream!"
