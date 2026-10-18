#!/bin/bash
set -e

DIR="$HOME/AntiVavilon"
FRAMES_DIR="$DIR/frames_render"
OUT_DIR="$DIR/output"
VIDEO_RAW="$OUT_DIR/oscilloscope_shorts.mp4"
AUDIO_MASTER="$OUT_DIR/mastered_audio.wav"
FINAL_PROMO="$OUT_DIR/radio102_announcer_promo.mp4"

mkdir -p "$FRAMES_DIR" "$OUT_DIR"

echo "[1/2] Рендеринг 300 кадров осциллографа (1080x1920, 10 секунд)..."
cat << 'PYEOF' > "$DIR/media_pipeline/gen_frames_10s.py"
import math
import os
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 1080, 1920
TOTAL_FRAMES = 300
FRAMES_DIR = "/data/data/com.termux/files/home/AntiVavilon/frames_render"

center_x, center_y = WIDTH // 2, HEIGHT // 2
scale = 430

for frame in range(TOTAL_FRAMES):
    img = Image.new("RGB", (WIDTH, HEIGHT), color=(4, 9, 7))
    draw = ImageDraw.Draw(img)

    # Координатная сетка осциллографа
    grid_color = (10, 28, 18)
    for x in range(0, WIDTH, 108):
        draw.line([(x, 0), (x, HEIGHT)], fill=grid_color, width=1)
    for y in range(0, HEIGHT, 120):
        draw.line([(0, y), (WIDTH, y)], fill=grid_color, width=1)

    delta = (2 * math.pi * frame) / TOTAL_FRAMES
    points = []
    
    # Гармоника 3:2 (Золотая квинта, 432 Гц)
    for t_step in range(1200):
        t = (2 * math.pi * t_step) / 1200
        x = center_x + scale * math.sin(3 * t + delta)
        y = center_y + scale * math.sin(2 * t)
        points.append((x, y))

    # Свечение фосфорного луча
    draw.line(points, fill=(10, 75, 35), width=9)
    draw.line(points, fill=(30, 205, 95), width=4)
    draw.line(points, fill=(215, 255, 225), width=2)

    img.save(os.path.join(FRAMES_DIR, f"frame_{frame:04d}.png"))
PYEOF

python "$DIR/media_pipeline/gen_frames_10s.py"

echo "[2/2] Компиляция видеопотока и сведение с мастером звука..."
ffmpeg -y -r 30 -i "$FRAMES_DIR/frame_%04d.png" -i "$AUDIO_MASTER" \
       -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 \
       -c:a aac -b:a 192k -shortest \
       "$FINAL_PROMO"

# Сохраняем и сырой видеоряд на будущее
cp "$FINAL_PROMO" "$VIDEO_RAW"

echo "============================================================"
echo "[УСПЕШНО] Эфирный промо-ролик с диктором готов:"
echo "  • Файл: $FINAL_PROMO"
echo "  • Размер: $(du -h "$FINAL_PROMO" | cut -f1)"
echo "============================================================"
