#!/data/data/com.termux/files/usr/bin/bash

PLAYLIST_DIR="$HOME/AntiVavilon/playlist"

echo "📻 Запуск аудио-вещания Радио-102 (432 Гц)..."
while true; do
    for track in "$PLAYLIST_DIR"/*.mp3; do
        if [ -f "$track" ]; then
            echo "🎶 В эфире: $track"
            # Трансляция трека в icecast / local stream
            ffmpeg -re -i "$track" -af "asetrate=44100*432/440,aresample=44100" -c:a libmp3lame -b:a 128k -f mp3 http://localhost:8000/radio102 2>/dev/null
        fi
    done
    sleep 1
done
