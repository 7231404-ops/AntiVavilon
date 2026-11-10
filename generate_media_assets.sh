#!/data/data/com.termux/files/usr/bin/bash
set -e

DIR="$HOME/AntiVavilon"
POSTER="$DIR/poster_radio102.png"
VIDEO="$DIR/radio102_promo_vertical.mp4"
DATE_STR="$(date '+%d.%m.%Y')"
FONT="/system/fonts/Roboto-Regular.ttf"

echo "[*] 1. Генерация 2D-постера (1080x1920)..."
ffmpeg -y -f lavfi -i color=c=0x0a0f18:s=1080x1920:d=1 \
  -filter_complex "
    [0:v]drawbox=x=80:y=80:w=920:h=1760:color=0x00E5FF@0.4:t=4,
         drawbox=x=120:y=120:w=840:h=6:color=0x1DE9B6:t=fill,
         drawtext=fontfile='$FONT':text='РАДИО - 102':fontcolor=0x00E5FF:fontsize=72:x=(w-text_w)/2:y=300,
         drawtext=fontfile='$FONT':text='КОСТАНАЙ • ЭФИРНЫЙ КОНТУР':fontcolor=0x8892b0:fontsize=28:x=(w-text_w)/2:y=400,
         drawtext=fontfile='$FONT':text='НОЧНОЙ СТЕПНОЙ AMBIENT':fontcolor=0xFFFFFF:fontsize=52:x=(w-text_w)/2:y=900,
         drawtext=fontfile='$FONT':text='Суверенный строй 432 Гц':fontcolor=0x1DE9B6:fontsize=36:x=(w-text_w)/2:y=1000,
         drawbox=x=120:y=1500:w=840:h=2:color=0x00E5FF@0.3:t=fill,
         drawtext=fontfile='$FONT':text='ДАТА ВЫПУСКА $DATE_STR':fontcolor=0x8892b0:fontsize=26:x=(w-text_w)/2:y=1560[out]
  " -map "[out]" -frames:v 1 "$POSTER"

echo "[*] 2. Сборка вертикального промо 9:16 (калиброванный тон 432 Гц)..."
ffmpeg -y -loop 1 -i "$POSTER" -f lavfi -i "sine=frequency=432:duration=5" \
  -c:v libx264 -tune stillimage -t 5 -pix_fmt yuv420p -c:a aac -b:a 192k \
  -shortest "$VIDEO"

echo "[OK] Ассеты успешно собраны."
