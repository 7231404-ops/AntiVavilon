#!/usr/bin/env python3
import os
import math
import random
import subprocess
from PIL import Image, ImageDraw

width, height = 720, 1280
frames = 120
fps = 30
frames_dir = "/data/data/com.termux/files/home/AntiVavilon/frames"
output_video = "/data/data/com.termux/files/home/AntiVavilon/line_art_intro.mp4"

os.makedirs(frames_dir, exist_ok=True)

print("🎨 Рендеринг кадров анимации созвездий...")

# Генерация звездного фона
random.seed(42)
stars = [(random.randint(0, width), random.randint(0, height), random.uniform(0.05, 0.2)) for _ in range(200)]

for f in range(frames):
    img = Image.new('RGB', (width, height), color=(7, 10, 19))
    draw = ImageDraw.Draw(img)
    
    # 1. Отрисовка мерцающих звезд
    for sx, sy, speed in stars:
        bright = int(130 + 125 * math.sin(f * speed))
        draw.ellipse([sx-1, sy-1, sx+1, sy+1], fill=(bright, bright, bright))
        
    # 2. Плавная прорисовка векторной линии рук (Line-Art progress)
    progress = min(1.0, f / 90.0)
    pts = []
    
    for t in range(int(100 * progress)):
        rad = (t / 100.0) * math.pi
        x = int(360 + 180 * math.cos(rad) * math.sin(rad))
        y = int(640 - 260 * math.sin(rad))
        pts.append((x, y))
        
    if len(pts) > 1:
        draw.line(pts, fill=(255, 255, 255), width=3)
        # Свечение узловой точки созвездия
        last_x, last_y = pts[-1]
        draw.ellipse([last_x-4, last_y-4, last_x+4, last_y+4], fill=(255, 255, 255))
        draw.ellipse([last_x-8, last_y-8, last_x+8, last_y+8], outline=(160, 180, 255), width=1)

    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.png")
    img.save(frame_path)

print("🎬 Сборка видео через FFmpeg...")

# Сборка готового MP4 через FFmpeg
cmd = [
    "ffmpeg", "-y", "-framerate", str(fps),
    "-i", f"{frames_dir}/frame_%04d.png",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    output_video
]

subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Очистка временных кадров
for f in os.listdir(frames_dir):
    os.remove(os.path.join(frames_dir, f))
os.rmdir(frames_dir)

print(f"✅ Готово! Видео сохранено: {output_video}")
