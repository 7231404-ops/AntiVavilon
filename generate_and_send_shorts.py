#!/usr/bin/env python3
import math
import wave
import struct
import subprocess
import os

BASE_DIR = os.path.expanduser("~/AntiVavilon")
import os as _os; from pathlib import Path as _P
TOKEN = _os.getenv("TELEGRAM_BOT_TOKEN") or (_P(__file__).resolve().parents[1] / "data/bot_token.txt").read_text().strip() if (_P(__file__).resolve().parents[1] / "data/bot_token.txt").exists() else (_P("data/bot_token.txt").read_text().strip() if _P("data/bot_token.txt").exists() else "")
CHAT_ID = "1853566764"

audio_path = os.path.join(BASE_DIR, "oscillo_432hz.wav")
video_path = os.path.join(BASE_DIR, "shorts_a18_432hz.mp4")

# 1. Синтез 432 Гц
duration = 15
sr = 44100
with wave.open(audio_path, 'w') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(sr)
    buf = bytearray()
    for i in range(int(duration * sr)):
        t = i / sr
        s = 0.7 * math.sin(2 * math.pi * 432.0 * t) + 0.15 * math.sin(2 * math.pi * 864.0 * t)
        env = min(1.0, t / 0.5) * min(1.0, (duration - t) / 0.5)
        val = int(s * env * 32767.0)
        buf.extend(struct.pack('<h', max(-32768, min(32767, val))))
    f.writeframes(buf)

print("[1/3] Аудио 432 Гц синтезировано.")

# Поиск шрифта в Android/Termux
font_path = "/system/fonts/Roboto-Regular.ttf"
if not os.path.exists(font_path):
    font_path = "/system/fonts/DroidSans.ttf"
font_param = f":fontfile='{font_path}'" if os.path.exists(font_path) else ""

# 2. Фильтр без лишних сплиттеров и с жестким экранированием
filter_complex = (
    "[1:a]showwaves=s=1000x550:mode=line:colors=0x00ffcc:scale=sqrt,format=rgba[waves];"
    "[0:v][waves]overlay=(W-w)/2:(H-h)/2[v1];"
    f"[v1]drawtext=text='A18.SYSTEMS'{font_param}:fontcolor=0x38bdf8:fontsize=52:x=(w-text_w)/2:y=260,"
    f"drawtext=text='СЛАВЯНСКИЙ РЕЗОНАНС 432 Гц'{font_param}:fontcolor=0x10b981:fontsize=40:x=(w-text_w)/2:y=340,"
    f"drawtext=text='ФОРМУЛА\\: 0 + 0 \\= 1'{font_param}:fontcolor=0xffffff:fontsize=64:x=(w-text_w)/2:y=450,"
    f"drawtext=text='АНТИВАВИЛОН • ОСЦИЛЛОГРАФ ИСТИНЫ'{font_param}:fontcolor=0x94a3b8:fontsize=30:x=(w-text_w)/2:y=H-360,"
    f"drawtext=text='ст. КОСТАНАЙ (ТЧ-20) • 100% АВТОНОМИЯ'{font_param}:fontcolor=0xf59e0b:fontsize=34:x=(w-text_w)/2:y=H-290[vout]"
)

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", f"color=c=0x060913:s=1080x1920:d={duration}",
    "-i", audio_path,
    "-filter_complex", filter_complex,
    "-map", "[vout]", "-map", "1:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
    "-c:a", "aac", "-b:a", "192k",
    "-shortest", video_path
]

print("[2/3] Рендеринг видеоролика Shorts...")
subprocess.run(cmd, check=True)

# 3. Отправка видеофайла в Telegram через curl multipart
print("[3/3] Выгрузка видео в Telegram...")
caption = (
    "📐 *ВИРАЛЬНЫЙ SHORTS: A18.SYSTEMS / РАДИО-102*\n\n"
    "• Частота: *432.000 Гц* (природный эталон)\n"
    "• Формула монетизации: `0 + 0 = 1`\n"
    "• Локация: *ст. Костанай (ТЧ-20)*\n"
    "• Доказательная цепочка: `SHA-256 Verified`"
)

curl_cmd = [
    "curl", "-s",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{video_path}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=Markdown",
    f"https://api.telegram.org/bot{TOKEN}/sendVideo"
]

subprocess.run(curl_cmd, check=True)
print("✅ Видеоролик успешно отправлен в Telegram!")
