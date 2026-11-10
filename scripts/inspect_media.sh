#!/data/data/com.termux/files/usr/bin/bash
if [ -z "$1" ]; then
    echo "Использование: ./inspect_media.sh /путь/к/видео.mp4"
    exit 1
fi
python3 /data/data/com.termux/files/home/AntiVavilon/scripts/media_inspector.py "$1" && \
python3 /data/data/com.termux/files/home/AntiVavilon/scripts/media_synthesizer.py
