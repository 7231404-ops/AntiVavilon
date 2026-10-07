#!/usr/bin/env python3
import os
import subprocess
import math

OUT_DIR = os.path.expanduser("~/AntiVavilon/media/promo")
os.makedirs(OUT_DIR, exist_ok=True)
VIDEO_PATH = os.path.join(OUT_DIR, "oscilloscope_0_0_1.mp4")

# 1. Генерация 15-секундного вертикального Shorts (1080x1920) с фигурой Лиссажу и гармоникой 432 Гц
# Физический осциллограф: X = sin(432*t), Y = cos(432*1.5*t), неоновый зелёный цвет фосфора
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi",
    "-i", "sine=frequency=432:sample_rate=48000:duration=15",
    "-f", "lavfi",
    "-i", (
        "nullsrc=s=1080x1920:d=15:r=30,"
        "geq=r='0':"
        "g='255*exp(-pow(hypot(X-540-320*sin(2*PI*0.5*T),Y-960-320*cos(3*PI*0.5*T)),2)/180) + "
        "180*exp(-pow(hypot(X-540-300*sin(4*PI*0.5*T),Y-960-300*sin(3*PI*0.5*T)),2)/90)':"
        "b='40*exp(-pow(hypot(X-540),2)/400)',"
        "drawgrid=width=1:height=1:color=0x003300@0.4:x=60:y=60,"
        "drawtext=text='0 + 0 = 1':fontcolor=0x00FF66:fontsize=72:x=(w-text_w)/2:y=280,"
        "drawtext=text='TCH-20 • OSCILLOSCOPE 432 Hz':fontcolor=0x00AA44:fontsize=36:x=(w-text_w)/2:y=380,"
        "drawtext=text='SOVEREIGN CORE / KOSTANAY':fontcolor=0x00FF66:fontsize=32:x=(w-text_w)/2:y=h-320"
    ),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
    "-c:a", "aac", "-b:a", "192k",
    VIDEO_PATH
]

print("[+] Генерация математического Shorts с осциллографом (432 Гц)...")
res = subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
if res.returncode != 0:
    print("[-] Ошибка генерации видео:", res.stderr.decode()[:300])
    exit(1)

print(f"[✓] Видео успешно собрано: {VIDEO_PATH}")

# 2. Выгрузка в Telegram через системного бота @A18_SYSTEMS_bot
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if TOKEN and CHAT_ID:
    print("[+] Отправка Shorts в Telegram...")
    caption = "⚡️ Математика узла ТЧ-20: 0 + 0 = 1\nГармоника 432 Гц • Осциллограмма несущей частоты"
    send_cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{TOKEN}/sendVideo",
        "-F", f"chat_id={CHAT_ID}",
        "-F", f"video=@{VIDEO_PATH}",
        "-F", f"caption={caption}"
    ]
    subprocess.run(send_cmd)
    print("[✓] Видео выгружено в Telegram-канал/пульт.")
else:
    print("[i] Токены TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID не заданы в env. Файл сохранен локально для ручной отправки.")
