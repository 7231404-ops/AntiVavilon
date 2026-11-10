#!/usr/bin/env python3
import os
import glob
import subprocess
import urllib.request
import urllib.parse
import json

BASE = os.path.expanduser("~/AntiVavilon")
MEDIA_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(MEDIA_DIR, exist_ok=True)
OUTPUT = os.path.join(MEDIA_DIR, "radio102_vibe.mp4")

# Ищем первый попавшийся реальный mp3 трек
tracks = glob.glob(os.path.join(BASE, "music", "tracks", "*.mp3"))
if not tracks:
    tracks = glob.glob(os.path.join(BASE, "music", "*.mp3"))

if not tracks:
    print("[-] Ошибка: треки не найдены в music/")
    exit(1)

AUDIO_FILE = tracks[0]
print(f"[*] Используем трек: {os.path.basename(AUDIO_FILE)}")

TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")
CHAT_ID = "1853566764"

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[1/2] Рендерим 15-секундный промо-клип Radio-102...")

# Фильтр: 
# 1. Тёмный глубокий фон с виньеткой 1080x1920
# 2. Нижняя плашка звуковой волны трека (showwaves) цвета кибер-бирюзы
# 3. Крупная типографика без пищалок и формул
cmd = [
    "ffmpeg", "-y",
    "-ss", "00:00:15",
    "-t", "15",
    "-i", AUDIO_FILE,
    "-f", "lavfi",
    "-i", "color=c=#080d14:s=1080x1920:d=15",
    "-filter_complex",
    "[0:a]asplit=2[a_out][a_wave];"
    "[a_wave]showwaves=s=1080x360:mode=cline:colors=0x00ff88@0.75:scale=sqrt[wave];"
    "[1:v][wave]overlay=0:H-380[bg_wave];"
    "[bg_wave]drawtext=text='RADIO 102':fontsize=84:fontcolor=white:x=(w-text_w)/2:y=650,"
    "drawtext=text='• В ЭФИРЕ •':fontsize=32:fontcolor=0x00ff88:x=(w-text_w)/2:y=760,"
    "drawtext=text='ГОЛОС И ЗВУК КОСТАНАЯ':fontsize=40:fontcolor=0x94a3b8:x=(w-text_w)/2:y=830,"
    "drawtext=text='webapp.a18.systems':fontsize=36:fontcolor=0x38bdf8:x=(w-text_w)/2:y=1350[v_out]",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    OUTPUT
]

subprocess.run(cmd, check=True)
print("[2/2] Видео готово! Отправляем в Telegram...")

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
boundary = "----WebKitFormBoundaryA18Systems"

with open(OUTPUT, "rb") as f:
    video_data = f.read()

payload = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
    f"{CHAT_ID}\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="caption"\r\n\r\n'
    f"📻 *Radio-102 · Костанай*\nПрямой эфир и витрина заказов: webapp.a18.systems\n\n#Radio102 #Костанай\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="parse_mode"\r\n\r\n'
    f"Markdown\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="video"; filename="radio102_vibe.mp4"\r\n'
    f"Content-Type: video/mp4\r\n\r\n"
).encode("utf-8") + video_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

req = urllib.request.Request(url, data=payload)
req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

with urllib.request.urlopen(req) as resp:
    print("[+] Доставлено в Telegram:", resp.status)

