#!/data/data/com.termux/files/usr/bin/bash

BASE_DIR="$HOME/AntiVavilon"
RADIO_DIR="$BASE_DIR/media/radio"
PLAYLIST="$RADIO_DIR/playlist.m3u"
LOGFILE="$BASE_DIR/rotation.log"

echo "[$(date)] 🔄 Запуск рандомизации плейлиста..." >> "$LOGFILE"

# 1. Перемешиваем треки в папке радио
if [ -d "$RADIO_DIR" ]; then
  cd "$RADIO_DIR" || exit 0
  find . -maxdepth 1 -type f -name "*.mp3" | sort -R > "$PLAYLIST"
  TRACK_COUNT=$(wc -l < "$PLAYLIST")
  echo "[$(date)] ✅ Плейлист обновлён! Треков: $TRACK_COUNT" >> "$LOGFILE"
fi

# 2. Обновляем контрольные суммы SHA-256
cd "$BASE_DIR" || exit 0
find . -type f \( -name "*.py" -o -name "*.sh" -o -name "*.mp3" -o -name "*.wav" \) ! -path "./checksums.sha256" -exec sha256sum {} + > "$BASE_DIR/checksums.sha256" 2>/dev/null

exit 0
