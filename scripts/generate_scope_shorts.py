#!/usr/bin/env python3
import os
import sys
import math
import subprocess
import urllib.request
import urllib.parse
from pathlib import Path

HOME_DIR = os.path.expanduser("~")
WORK_DIR = os.path.join(HOME_DIR, "AntiVavilon/media/shorts")
os.makedirs(WORK_DIR, exist_ok=True)

RAW_VIDEO = os.path.join(WORK_DIR, "scope_raw.mp4")
AUDIO_FILE = os.path.join(WORK_DIR, "scope_audio.wav")
FINAL_SHORTS = os.path.join(WORK_DIR, "math_oscilloscope_shorts.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 15  # Секунд (оптимально для Shorts / TikTok / Reels)
TOTAL_FRAMES = DURATION * FPS

print(f"[*] Генерация математического видеоряда ({WIDTH}x{HEIGHT}, {DURATION} сек)...")

# 1. Генерация кадров напрямую в пайп FFmpeg через чистый Python (без тяжелых библиотек)
ffmpeg_video_cmd = [
    "ffmpeg", "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{WIDTH}x{HEIGHT}",
    "-pix_fmt", "rgb24",
    "-r", str(FPS),
    "-i", "-",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "ultrafast",
    RAW_VIDEO
]

proc = subprocess.Popen(ffmpeg_video_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

center_x = WIDTH // 2
center_y = HEIGHT // 2
scale = 380

for f in range(TOTAL_FRAMES):
    t = f / FPS
    # Черный холст CRT
    buf = bytearray(WIDTH * HEIGHT * 3)
    
    # Математические коэффициенты: гармонический спирограф + фазовый дрейф
    a = 3.0
    b = 4.0
    delta = t * 1.8
    
    # Трассировка электронного луча (2000 точек на кадр)
    for step in range(2000):
        theta = step * 0.005
        # Параметрические уравнения фазовой интерференции
        r = scale * (0.85 + 0.15 * math.sin(t * 3.0 + theta * 2.0))
        x = int(center_x + r * math.sin(a * theta + delta) * math.cos(theta * 0.5))
        y = int(center_y + r * math.sin(b * theta) * math.sin(theta * 0.5))
        
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            idx = (y * WIDTH + x) * 3
            # Эффект свечения люминофора (зеленый CRT-пик)
            buf[idx] = min(255, buf[idx] + 25)         # R
            buf[idx + 1] = min(255, buf[idx + 1] + 160) # G
            buf[idx + 2] = min(255, buf[idx + 2] + 45)  # B
            
    proc.stdin.write(buf)

proc.stdin.close()
proc.wait()
print("[+] Видеоряд сгенерирован.")

# 2. Синтез аналогового звука 432 Гц с частотной модуляцией Лиссажу
print("[*] Синтез аналоговой звуковой дорожки...")
ffmpeg_audio_cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi",
    "-i", f"sine=frequency=432:duration={DURATION}",
    "-af", "tremolo=f=4.0:d=0.7,volume=0.8",
    AUDIO_FILE
]
subprocess.run(ffmpeg_audio_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 3. Финальный монтаж: наложение оверлея формулы, CRT-сканлайнов и сведение
print("[*] Сборка вертикального Shorts (1080x1920) с оверлеем...")
filter_complex = (
    "[0:v]drawtext=text='HARMONIC POLAR RESONANCE':fontcolor=0x39FF14:fontsize=48:x=(w-text_w)/2:y=240,"
    "drawtext=text='f(t) = sin(3θ + φ) × cos(θ/2)':fontcolor=0x00FF66:fontsize=38:x=(w-text_w)/2:y=310,"
    "drawtext=text='ANTI-VAVILON CORE • 432 Hz':fontcolor=white:fontsize=32:x=(w-text_w)/2:y=h-260[v]"
)

ffmpeg_mux_cmd = [
    "ffmpeg", "-y",
    "-i", RAW_VIDEO,
    "-i", AUDIO_FILE,
    "-filter_complex", filter_complex,
    "-map", "[v]",
    "-map", "1:a",
    "-c:v", "libx264",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    FINAL_SHORTS
]
subprocess.run(ffmpeg_mux_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"[OK] Shorts готов: {FINAL_SHORTS} ({os.path.getsize(FINAL_SHORTS)} байт)")

# 4. Выгрузка в Telegram-канал управления
print("[*] Отправка видеоролика в Telegram...")
TOKEN = None
CHAT_ID = None

for env_path in [f"{HOME_DIR}/AntiVavilon/.control_channel.env", f"{HOME_DIR}/AntiVavilon/config/.telegram.env"]:
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("BOT_TOKEN=") or line.startswith("TELEGRAM_BOT_TOKEN="):
                    TOKEN = line.split("=", 1)[1].strip().strip('"').strip("'")
                if line.startswith("CHAT_ID=") or line.startswith("TELEGRAM_CHAT_ID=") or line.startswith("ADMIN_CHAT_ID="):
                    CHAT_ID = line.split("=", 1)[1].strip().strip('"').strip("'")

if TOKEN and CHAT_ID:
    caption = "⚡ [AntiVavilon Shorts Engine]\n📐 Гармоническая интерференция на CRT-осциллографе (432 Гц)\nМоделирование параметрического спирографа."
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{TOKEN}/sendVideo",
        "-F", f"chat_id={CHAT_ID}",
        "-F", f"video=@{FINAL_SHORTS}",
        "-F", f"caption={caption}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if '"ok":true' in res.stdout:
        print("[+] Shorts успешно доставлен в ваш Telegram!")
    else:
        print(f"[!] Ошибка отправки в Telegram: {res.stdout}")
else:
    print("[!] Учётные данные Telegram не найдены.")
