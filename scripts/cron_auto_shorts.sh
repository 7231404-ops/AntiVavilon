#!/bin/sh
set -e

BASE_DIR="$HOME/AntiVavilon"
MEDIA_DIR="$BASE_DIR/media"
OUT_VIDEO="$MEDIA_DIR/oscilloscope_shorts_0_plus_0_eq_1.mp4"
LOG_FILE="$BASE_DIR/logs/auto_shorts.log"

mkdir -p "$MEDIA_DIR" "$BASE_DIR/logs"

# 1. Генерация ролика 432 Гц (4 сек, 720x1280)
ffmpeg -y \
  -f lavfi -i "color=c=0x0b131e:s=720x1280:d=4:r=30" \
  -f lavfi -i "sine=frequency=432:duration=4" \
  -vf "drawgrid=width=40:height=40:thickness=1:color=0x153525@0.8, \
       drawbox=x=40:y=200:w=640:h=640:color=0x00ff88@0.5:t=2, \
       drawtext=text='A18 QUANTUM OSCILLOSCOPE // 432 Hz':x=60:y=240:fontsize=24:fontcolor=0x00ff88, \
       drawtext=text='0 + 0 = 1 // COHERENT LOCK':x=60:y=280:fontsize=32:fontcolor=0xd4af37, \
       drawtext=text='SOVEREIGN NODE HARMONICS':x=60:y=780:fontsize=22:fontcolor=0x9ca3af" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 128k \
  "$OUT_VIDEO" >> "$LOG_FILE" 2>&1

# 2. Потоковая отправка в канал управления
"$BASE_DIR/scripts/dispatch_shorts_tg.sh" "$OUT_VIDEO" >> "$LOG_FILE" 2>&1
echo "[$(date '+%Y-%m-%d %H:%M:%S')] CRON_AUTO_SHORTS_DISPATCHED" >> "$LOG_FILE"
