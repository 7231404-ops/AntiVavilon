#!/data/data/com.termux/files/usr/bin/bash
set -u
cd ~/AntiVavilon

LOG_FILE="logs/radio_broadcast.log"
mkdir -p logs broadcast_output

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Запуск вещательного демона Radio 102..." >> "$LOG_FILE"

while true; do
    # 1. Формируем новый список треков
    ./make_broadcast_slot.sh >/dev/null 2>&1
    
    SLOT_TIME=$(date '+%Y%m%d_%H%M%S')
    TARGET_MP3="broadcast_output/slot_${SLOT_TIME}.mp3"
    
    # 2. Рендерим нормализованный вещательный блок
    ffmpeg -y -f concat -safe 0 -i ffmpeg_concat.txt \
      -af "aresample=44100:async=1,aformat=channel_layouts=stereo" \
      -c:a libmp3lame -b:a 128k \
      "$TARGET_MP3" >> "$LOG_FILE" 2>&1
      
    # 3. Обновляем симлинк на текущий живой эфир для плееров и веб-интерфейса
    ln -sf "$TARGET_MP3" current_live.mp3
    
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Сгенерирован новый блок: $TARGET_MP3" >> "$LOG_FILE"
    
    # Ротация архива: храним только последние 12 собранных часов
    ls -1t broadcast_output/slot_*.mp3 | tail -n +13 | xargs -r rm --
    
    # Пауза перед следующей генерацией (или цикл по длительности трека)
    sleep 3600
done
