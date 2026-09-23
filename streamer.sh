#!/data/data/com.termux/files/usr/bin/bash
RADIO_DIR="/data/data/com.termux/files/home/AntiVavilon/media/radio"
PLAYLIST="$RADIO_DIR/playlist.m3u"
CONCAT_FILE="$RADIO_DIR/ffmpeg_concat.txt"

# Формируем файл конкатенации для ffmpeg
generate_concat() {
    > "$CONCAT_FILE"
    while read -r line; do
        # Проверяем реальное наличие файла
        track=$(echo "$line" | tr -d '\r')
        if [ -f "$track" ]; then
            echo "file '$track'" >> "$CONCAT_FILE"
        fi
    done < "$PLAYLIST"
}

while true; do
    generate_concat
    
    # Запускаем ffmpeg в режиме непрерывного бесконечного стрима
    # stream_loop -1 зацикливает плейлист БЕЗ разрыва связи с сервером
    ffmpeg -re -f concat -safe 0 -stream_loop -1 -i "$CONCAT_FILE" \
           -acodec libmp3lame -b:a 128k -ar 44100 -ac 2 \
           -content_type audio/mpeg -f mp3 \
           icecast://source:hackme2026@127.0.0.1:8000/live >/dev/null 2>&1
           
    sleep 2
done
