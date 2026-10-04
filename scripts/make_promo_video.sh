#!/usr/bin/env bash
set -e

BASE_DIR="$HOME/AntiVavilon"
AUDIO_SRC="$BASE_DIR/inbox/radio102_promo_day.mp3"
OUT_VIDEO="$BASE_DIR/media/radio102_promo_vertical.mp4"

if [ ! -f "$AUDIO_SRC" ]; then
    echo "[ERR] Аудиофайл не найден: $AUDIO_SRC"
    exit 1
fi

mkdir -p "$BASE_DIR/media"

FONT="/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
if [ ! -f "$FONT" ]; then
    FONT="/system/fonts/Roboto-Bold.ttf"
fi

echo "[1/2] Рендеринг видео 1080x1920 (showwaves + 432 Hz)..."

ffmpeg -y \
  -f lavfi -i color=c=0x0d1117:s=1080x1920:r=25 \
  -i "$AUDIO_SRC" \
  -filter_complex "\
    [1:a]showwaves=s=960x360:mode=cline:colors=0x00ffcc|0xffaa00:scale=cbrt[wave]; \
    [0:v][wave]overlay=(W-w)/2:(H-h)/2[bg_wave]; \
    [bg_wave]drawtext=fontfile='${FONT}':text='РАДИО-102':fontcolor=white:fontsize=72:x=(w-text_w)/2:y=380, \
    drawtext=fontfile='${FONT}':text='ЕСТЕСТВЕННЫЙ СТРОЙ 432 Гц':fontcolor=0x00ffcc:fontsize=40:x=(w-text_w)/2:y=480, \
    drawtext=fontfile='${FONT}':text='УЗЕЛ КОСТАНАЙ ТЧ-20':fontcolor=0x8892b0:fontsize=34:x=(w-text_w)/2:y=540, \
    drawtext=fontfile='${FONT}':text='АВТОНОМНЫЙ ЭФИР - ВОССТАНОВЛЕНИЕ':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=1380, \
    drawtext=fontfile='${FONT}':text='Слушать онлайн - порт 8088':fontcolor=0xffaa00:fontsize=34:x=(w-text_w)/2:y=1460, \
    drawtext=fontfile='${FONT}':text='Витрина узла в Telegram-пульте':fontcolor=0x8892b0:fontsize=30:x=(w-text_w)/2:y=1520[outv]" \
  -map "[outv]" \
  -map 1:a \
  -c:v libx264 \
  -preset veryfast \
  -pix_fmt yuv420p \
  -c:a aac \
  -b:a 192k \
  -shortest \
  "$OUT_VIDEO"

echo "[2/2] Видео готово:"
ls -lh "$OUT_VIDEO"
