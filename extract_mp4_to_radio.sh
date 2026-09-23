#!/bin/bash
TARGET_DIR=~/AntiVavilon/music
mkdir -p "$TARGET_DIR"

echo "🔍 Поиск MP4 файлов в хранилище..."
# Ищем видео в стандартных папках Termux и загрузок
find /sdcard/Download /sdcard/Movies /sdcard/DCIM ~/ -type f -name "*.mp4" 2>/dev/null | while read -r video; do
    fname=$(basename "$video" .mp4)
    out_mp3="$TARGET_DIR/${fname}.mp3"
    
    if [ ! -f "$out_mp3" ]; then
        echo "🎬 Извлекаем аудио: $fname"
        ffmpeg -y -i "$video" -vn -acodec libmp3lame -q:a 2 "$out_mp3" > /dev/null 2>&1
    fi
done

echo "✅ Все MP3 успешно добавлены в эфирную сетку!"
ls -lh "$TARGET_DIR"/*.mp3
