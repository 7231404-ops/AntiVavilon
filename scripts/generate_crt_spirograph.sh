#!/usr/bin/env bash
set -e

OUT_DIR="$HOME/AntiVavilon/ready_to_publish"
OUT_FILE="$OUT_DIR/crt_spirograph_432hz.mp4"
mkdir -p "$OUT_DIR"

echo "=== [AntiVavilon Shorts Engine] Сборка CRT-Спирографа (432 Гц) ==="

ffmpeg -y \
  -f lavfi -i "sine=frequency=432:sample_rate=48000:duration=15" \
  -f lavfi -i "sine=frequency=432.5:sample_rate=48000:duration=15" \
  -filter_complex \
  "[0:a][1:a]amerge=inputs=2,asplit=2[aud_in][aud_play]; \
   [aud_in]avectorscope=s=1080x1920:m=lissajous:r=25:rc=0:gc=255:bc=80:zoom=1.4:draw=line[scope]; \
   [scope]curves=green='0/0 0.5/0.8 1/1':blue='0/0 1/0.2'[glow]; \
   [glow]drawtext=text='A18 // HARMONIC INTERFERENCE':fontcolor=0x00FF66:fontsize=42:x=(w-text_w)/2:y=180:box=1:boxcolor=black@0.6:boxborderw=10, \
         drawtext=text='BASE - 432.0 Hz | CRT BEAM OSCILLATION':fontcolor=0x88FFAA:fontsize=28:x=(w-text_w)/2:y=240, \
         drawtext=text='TCH-20 SUVEREIGN NODE // ANTI-BABYLON':fontcolor=0x55AA77:fontsize=26:x=(w-text_w)/2:y=h-200[vid_out]" \
  -map "[vid_out]" -map "[aud_play]" \
  -c:v libx264 -pix_fmt yuv420p -preset veryfast -b:v 3000k \
  -c:a aac -b:a 192k \
  "$OUT_FILE"

echo "=== Готово: $OUT_FILE ==="
