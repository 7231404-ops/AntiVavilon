#!/usr/bin/env python3
import os
import subprocess
import urllib.request

BASE = os.path.expanduser("~/AntiVavilon")
MEDIA_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(MEDIA_DIR, exist_ok=True)
OUTPUT = os.path.join(MEDIA_DIR, "radio102_real_music.mp4")

AUDIO_FILE = os.path.join(BASE, "audio", "Turn On The Light.mp3")
if not os.path.exists(AUDIO_FILE):
    AUDIO_FILE = os.path.join(BASE, "audio", "stepnaya_doroga.mp3")

TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")
CHAT_ID = "1853566764"

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print(f"[*] Сборка клипа на базе живого трека: {os.path.basename(AUDIO_FILE)}")

filter_desc = (
    "[0:a]volume=1.2[a_norm];"
    "[1:v]"
    "drawtext=text='RADIO 102':fontsize=92:fontcolor=white:x=(w-text_w)/2:y=620,"
    "drawtext=text='МУЗЫКА ТВОЕГО ГОРОДА':fontsize=38:fontcolor=0x00ff88:x=(w-text_w)/2:y=740,"
    "drawtext=text='КОСТАНАЙ • В ЭФИРЕ':fontsize=34:fontcolor=0x94a3b8:x=(w-text_w)/2:y=810,"
    "drawtext=text='webapp.a18.systems':fontsize=48:fontcolor=0x38bdf8:x=(w-text_w)/2:y=1300[v_out]"
)

cmd = [
    "ffmpeg", "-y",
    "-ss", "00:00:30",
    "-t", "15",
    "-i", AUDIO_FILE,
    "-f", "lavfi",
    "-i", "color=c=#0a0f1d:s=1080x1920:d=15",
    "-filter_complex", filter_desc,
    "-map", "[v_out]",
    "-map", "[a_norm]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "256k",
    OUTPUT
]

subprocess.run(cmd, check=True)
print("[+] Видео отрендерено. Отправляем в Telegram...")

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
boundary = "----WebKitFormBoundaryA18SystemsReal"

with open(OUTPUT, "rb") as f:
    video_data = f.read()

payload = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
    f"{CHAT_ID}\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="caption"\r\n\r\n'
    f"📻 *Radio-102 · Музыка твоего города*\n\nЖивой трек Turn On The Light в эфире Radio-102.\n👉 webapp.a18.systems\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="parse_mode"\r\n\r\n'
    f"Markdown\r\n"
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="video"; filename="radio102_real_music.mp4"\r\n'
    f"Content-Type: video/mp4\r\n\r\n"
).encode("utf-8") + video_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

req = urllib.request.Request(url, data=payload)
req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

with urllib.request.urlopen(req) as resp:
    print("[+] Отправлено в Telegram, статус:", resp.status)
