#!/usr/bin/env bash
BASE_DIR="$HOME/AntiVavilon"
ASSETS_DIR="$BASE_DIR/assets"
OUTPUT_DIR="$BASE_DIR/output"
COVER_IMG="$ASSETS_DIR/cover_engineer.jpg"
OUTPUT_VIDEO="$OUTPUT_DIR/tch20_crt_production.mp4"

TITLE="${1:-TCH-20 SOVEREIGN NODE}"
CAUSE="${2:-STATUS: PATROL 432 Hz}"

mkdir -p "$ASSETS_DIR" "$OUTPUT_DIR"

if [ ! -f "$COVER_IMG" ]; then
    ffmpeg -y -f lavfi -i color=c=0x0a0f0d:s=1080x1920:d=1 -vframes 1 "$COVER_IMG" -loglevel error
fi

# Экранирование спецсимволов для drawtext в FFmpeg
SAFE_TITLE=$(echo "$TITLE" | sed "s/[:'\\\]/ /g")
SAFE_CAUSE=$(echo "$CAUSE" | sed "s/[:'\\\]/ /g")

ffmpeg -y \
  -loop 1 -t 15 -i "$COVER_IMG" \
  -f lavfi -t 15 -i "sine=frequency=432:sample_rate=48000" \
  -filter_complex "
    [0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];
    nullsrc=s=260x220:d=15[screen_base];
    [screen_base]drawgrid=w=26:h=22:t=1:c=0x003311@0.6[grid];
    [bg][grid]overlay=180:440[comp1];
    [comp1]drawtext=text='TCH-20 ALERT SYSTEM':fontcolor=0x00FF66:fontsize=36:x=(w-text_w)/2:y=120:shadowcolor=black:shadowx=2:shadowy=2,
           drawtext=text='${SAFE_TITLE}':fontcolor=0xFFCC00:fontsize=28:x=(w-text_w)/2:y=180:shadowcolor=black:shadowx=2:shadowy=2,
           drawtext=text='${SAFE_CAUSE}':fontcolor=0x88FF99:fontsize=22:x=(w-text_w)/2:y=1760:shadowcolor=black:shadowx=2:shadowy=2,
           drawtext=text='ANTI-VAVILON // 432 Hz SECURE CORE':fontcolor=0x00FF66:fontsize=20:x=(w-text_w)/2:y=1820:shadowcolor=black:shadowx=2:shadowy=2[final]
  " \
  -map "[final]" -map 1:a \
  -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 \
  -c:a aac -b:a 192k \
  "$OUTPUT_VIDEO" -loglevel error

if [ $? -eq 0 ]; then
    echo "$OUTPUT_VIDEO"
else
    echo "ERROR"
fi
