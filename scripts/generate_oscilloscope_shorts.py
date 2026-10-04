#!/usr/bin/env python3
import os
import math
import subprocess
import urllib.request
import urllib.parse
import json

BASE = os.path.expanduser("~/AntiVavilon")
MEDIA_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(MEDIA_DIR, exist_ok=True)

OUTPUT_VIDEO = os.path.join(MEDIA_DIR, "oscilloscope_432hz.mp4")
TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")
CHAT_ID = "1853566764"

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[1/3] Генерация математического Shorts видео 9:16 (432 Гц)...")

# Генерация 15-секундного видео через ffmpeg:
# - Генератор 432 Гц + 648 Гц гармоники
# - Векторный осциллограф (avectorscope / lissajous)
# - Рендер 1080x1920 вертикально с неоновым свечением
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi",
    "-i", "sine=frequency=432:sample_rate=48000:duration=15",
    "-f", "lavfi",
    "-i", "sine=frequency=648:sample_rate=48000:duration=15",
    "-filter_complex",
    "[0:a][1:a]amerge=inputs=2,asplit=2[a_out][a_scope];"
    "[a_scope]avectorscope=s=1080x1920:m=lissajous:draw=line:scale=log:rc=0:gc=255:bc=180:rf=0:gf=120:bf=80[scope];"
    "[scope]drawtext=text='АРХИТЕКТУРА ГАРМОНИИ':fontsize=48:fontcolor=white:x=(w-text_w)/2:y=280,"
    "drawtext=text='432 Hz • СЛАВЯНСКАЯ МЕРА':fontsize=32:fontcolor=0x00FFB4:x=(w-text_w)/2:y=350,"
    "drawtext=text='f(t) = [sin(3t), cos(2t)]':fontsize=36:fontcolor=white:x=(w-text_w)/2:y=h-360,"
    "drawtext=text='Резонанс золотого сечения 3\\:2':fontsize=28:fontcolor=0x94A3B8:x=(w-text_w)/2:y=h-300[v_out]",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "veryfast",
    "-c:a", "aac",
    "-b:a", "192k",
    OUTPUT_VIDEO
]

res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
if res.returncode != 0:
    print(f"[ERR] Ошибка ffmpeg: {res.stderr[-300:]}")
    exit(1)

print(f"[2/3] Видео собрано: {OUTPUT_VIDEO}")
file_size_mb = os.path.getsize(OUTPUT_VIDEO) / (1024 * 1024)
print(f"      Размер: {file_size_mb:.2f} МБ")

print("[3/3] Выгрузка в Telegram...")
caption = (
    "📐 <b>МАТЕМАТИКА РЕЗОНАНСА • 432 Гц</b>\n\n"
    "• Фигура Лиссажу: отношение частот 3:2 (чистая квинта)\n"
    "• Опорный строй природы без синтетического шума\n"
    "• Генерация узла ТЧ-20 • Антивавилон\n\n"
    "<i>#математика #осциллограф #432hz #наука #shorts</i>"
)

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
curl_cmd = [
    "curl", "-s", "-X", "POST", url,
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{OUTPUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]

send_res = subprocess.run(curl_cmd, capture_output=True, text=True)
if '"ok":true' in send_res.stdout:
    print("[OK] Shorts видео успешно выгружено в Telegram-пульт!")
else:
    print(f"[!] Ответ Telegram API: {send_res.stdout}")
