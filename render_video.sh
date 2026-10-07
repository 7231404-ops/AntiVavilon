#!/bin/bash
set -e

INPUT_IMG="media/presentations/roadmap.png"
INPUT_AUDIO="media/presentations/ecosystem_voiceover.mp3"
OUTPUT_VIDEO="media/presentations/ecosystem_pitch_16x9.mp4"

if [ ! -f "$INPUT_IMG" ]; then
    echo "❌ Ошибка: Файл $INPUT_IMG не найден! Скопируйте изображение дорожной карты."
    exit 1
fi

echo "⏳ Расчет длительности аудио..."
DURATION=$(ffprobe -i "$INPUT_AUDIO" -show_entries format=duration -v quiet -of csv="p=0")
FPS=25
TOTAL_FRAMES=$(python3 -c "import math; print(math.ceil($DURATION * $FPS))")

echo "🎬 Длительность: ${DURATION} сек (${TOTAL_FRAMES} кадров). Запуск рендера FFmpeg..."

# Эффект: плавный горизонтальный пролет (pan) слева направо с легким зумом
ffmpeg -y -loop 1 -i "$INPUT_IMG" -i "$INPUT_AUDIO" \
  -filter_complex "
    [0:v]scale=3840:2160,
    zoompan=z=1.12:x='(iw - iw/zoom) * (on/${TOTAL_FRAMES})':y='(ih - ih/zoom)*0.35':d=${TOTAL_FRAMES}:s=1920x1080:fps=${FPS}[v]
  " \
  -map "[v]" -map 1:a \
  -c:v libx264 -preset veryfast -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -shortest "$OUTPUT_VIDEO"

echo "✅ Видео успешно собрано: $OUTPUT_VIDEO"
