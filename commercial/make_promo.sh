#!/bin/bash
OUT_DIR="$HOME/AntiVavilon/media"
mkdir -p "$OUT_DIR"
OUTPUT_FILE="$OUT_DIR/radio102_promo_432hz.mp4"

# Поиск шрифта в системе
FONT="/system/fonts/Roboto-Regular.ttf"
if [ ! -f "$FONT" ]; then
  FONT="/system/fonts/DroidSans.ttf"
fi

# Генерация гармонического тона 432 Гц + визуализация волн + титры
ffmpeg -y \
  -f lavfi -i "sine=frequency=432:duration=30" \
  -f lavfi -i "color=c=0x0a0f1d:s=720x1280:d=30:r=25" \
  -filter_complex \
  "[0:a]showwaves=s=720x300:mode=cline:colors=0x00ffcc|0xffaa00[v_wave]; \
   [1:v][v_wave]overlay=(W-w)/2:(H-h)/2[v_bg]; \
   [v_bg]drawtext=fontfile='$FONT':text='РАДИО-102 (432 Гц)':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=200, \
         drawtext=fontfile='$FONT':text='АНТИВАВИЛОН - ГАРМОНИЯ ИСТОКА':fontcolor=0x00ffcc:fontsize=26:x=(w-text_w)/2:y=280, \
         drawtext=fontfile='$FONT':text='0 + 0 = 1 | СИСТЕМА В СТРОЮ':fontcolor=0xffaa00:fontsize=24:x=(w-text_w)/2:y=1050[outv]" \
  -map "[outv]" -map 0:a \
  -c:v libx264 -pix_fmt yuv420p -preset fast -c:a aac -b:a 192k \
  "$OUTPUT_FILE"

if [ -f "$OUTPUT_FILE" ] && [ -s "$OUTPUT_FILE" ]; then
  echo "✅ Видео успешно скомпилировано: $OUTPUT_FILE"
else
  echo "❌ Ошибка компиляции видео."
fi
