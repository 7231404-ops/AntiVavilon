#!/usr/bin/env python3
import subprocess
import math
import os

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 15  # Секунд
TOTAL_FRAMES = FPS * DURATION
OUT_FINAL = os.path.expanduser("~/AntiVavilon/math_oscilloscope_shorts.mp4")

print(f"=== ГЕНЕРАЦИЯ ВИРАЛЬНОГО SHORTS ({WIDTH}x{HEIGHT}, {FPS} FPS) ЧЕРЕЗ FFMPEG ===")

# Запуск прямого конвейера FFmpeg (принимает сырые RGB-пиксели через stdin)
cmd = [
    "ffmpeg", "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{WIDTH}x{HEIGHT}",
    "-pix_fmt", "rgb24",
    "-r", str(FPS),
    "-i", "-",  # Чтение видеокадров из стандартного ввода
    "-f", "lavfi",
    "-i", f"sine=frequency=432:sample_rate=44100:duration={DURATION}", # Тон 432 Гц
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-b:v", "4000k",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    OUT_FINAL
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

cx, cy = WIDTH // 2, HEIGHT // 2
radius = 380

for f in range(TOTAL_FRAMES):
    t = f / FPS
    # Создаем черный холст
    frame = bytearray(WIDTH * HEIGHT * 3)

    # 1. Круглая шкала осциллографа
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        x = int(cx + radius * math.cos(rad))
        y = int(cy + radius * math.sin(rad))
        idx = (y * WIDTH + x) * 3
        if 0 <= idx < len(frame) - 2:
            frame[idx] = 10; frame[idx+1] = 60; frame[idx+2] = 20

    # 2. Математика Лиссажу (соотношение частот 3:2, фазовый дрейф)
    delta = t * 2.2
    freq_x = 3.0
    freq_y = 2.0
    num_pts = 1600

    for i in range(num_pts):
        theta = (i / num_pts) * 2 * math.pi * 2
        px = int(cx + (radius - 50) * math.sin(freq_x * theta + delta))
        py = int(cy + (radius - 50) * math.sin(freq_y * theta))
        
        # Электронный зеленый луч (ядро + свечение ореола)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                idx = ((py + dy) * WIDTH + (px + dx)) * 3
                if 0 <= idx < len(frame) - 2:
                    if dx == 0 and dy == 0:
                        frame[idx] = 220; frame[idx+1] = 255; frame[idx+2] = 220  # Ядро
                    else:
                        frame[idx] = max(frame[idx], 30)
                        frame[idx+1] = max(frame[idx+1], 200)                      # Неон
                        frame[idx+2] = max(frame[idx+2], 50)

    proc.stdin.write(frame)
    if f % 60 == 0:
        print(f"Готово: {f}/{TOTAL_FRAMES} кадров...")

proc.stdin.close()
proc.wait()

print(f"\n✅ Видео собрано: {OUT_FINAL}")
print(f"Размер: {os.path.getsize(OUT_FINAL) // 1024} КБ")
