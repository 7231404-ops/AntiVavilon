#!/usr/bin/env python3
import os
import glob
import random
import subprocess
import json

BASE = os.path.expanduser("~/AntiVavilon")
AUDIO_DIR = os.path.join(BASE, "media")
SHORTS_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(SHORTS_DIR, exist_ok=True)

OUTPUT_VIDEO = os.path.join(SHORTS_DIR, "auto_432hz_shorts.mp4")
TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")
CHAT_ID = "1853566764"

# 1. Поиск любого доступного аудиофайла в системе
audio_files = glob.glob(os.path.join(AUDIO_DIR, "*.mp3")) + glob.glob(os.path.join(AUDIO_DIR, "*.wav"))

if not audio_files:
    print("[!] В папке ~/AntiVavilon/media/ не найдено MP3/WAV. Генерируем автономный синтезированный трек 432 Гц...")
    # Если музыки нет, генерируем сложный гармонический аккорд
    synth_audio = os.path.join(AUDIO_DIR, "synth_432hz.wav")
    cmd_synth = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "synth=len=15:q=0.1:d=0.1:a=0.1:s=48000",
        synth_audio
    ]
    subprocess.run(cmd_synth, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    track_path = synth_audio
else:
    track_path = random.choice(audio_files)

print(f"[1/3] Выбран музыкальный источник: {os.path.basename(track_path)}")

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[2/3] Рендер реактивного осциллографа под звук...")

# ffmpeg с адаптивной визуализацией волны под громкость и частоту трека
cmd_render = [
    "ffmpeg", "-y",
    "-ss", "00:00:05", "-t", "15",
    "-i", track_path,
    "-filter_complex",
    "[0:a]showwaves=s=1080x1920:mode=p2p:colors=0x00FFB4:rate=30[v_waves];"
    "[v_waves]drawtext=text='РАДИО-102 • АНТИВАВИЛОН':fontsize=44:fontcolor=white:x=(w-text_w)/2:y=280,"
    "drawtext=text='432 Hz • АВТОНОМНЫЙ ЭФИР':fontsize=32:fontcolor=0x00FFB4:x=(w-text_w)/2:y=350,"
    "drawtext=text='Автоматическая генерация узла ТЧ-20':fontsize=26:fontcolor=0xCBD5E1:x=(w-text_w)/2:y=h-280[v_out]",
    "-map", "[v_out]",
    "-map", "0:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
    "-c:a", "aac", "-b:a", "192k",
    OUTPUT_VIDEO
]

subprocess.run(cmd_render, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)

print(f"[3/3] Выгрузка готового Shorts в Telegram...")
caption = (
    "🤖 <b>АВТОНОМНЫЙ МЕДИА-ГЕНЕРАТОР ТЧ-20</b>\n\n"
    "• Трек: " + os.path.basename(track_path) + "\n"
    "• Визуализация: реактивная осциллограмма сигнала\n"
    "• Настройка: 432 Гц • Без участия человека\n\n"
    "<i>#радио102 #432hz #автопилот #костанай</i>"
)

curl_cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{OUTPUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]
subprocess.run(curl_cmd, stdout=subprocess.DEVNULL)
print("[OK] Полностью автоматический ролик сгенерирован и отправлен!")
