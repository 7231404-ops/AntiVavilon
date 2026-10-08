#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path
import urllib.request

DATA_DIR = Path.home() / "AntiVavilon/data"
ENV_FILE = Path.home() / "AntiVavilon/.control_channel.env"

TEMP_AUDIO = DATA_DIR / "radio102_soundtrack.wav"
RAW_VIDEO = DATA_DIR / "raw_ai_clip.mp4"
FINAL_VIDEO = DATA_DIR / "ai_radio102_short.mp4"

def load_env():
    conf = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                conf[k.strip()] = v.strip().strip('"').strip("'").strip()
    return conf

conf = load_env()
TG_TOKEN = conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT_ID = conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID", "")

# Получаем точную длительность исходного видео
probe_cmd = [
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", str(RAW_VIDEO)
]
dur = float(subprocess.check_output(probe_cmd).decode().strip() or "6.0")

print(f"🔊 Синтез атмосферного эфира Радио-102 (432 Гц, {dur:.1f} сек)...")
# Слой 1: Теплый пэд A432 + гармоники + суббас + шум дождя + фильтр
cmd_audio = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", f"sine=frequency=432:duration={dur}",
    "-f", "lavfi", "-i", f"sine=frequency=216:duration={dur}",
    "-f", "lavfi", "-i", f"sine=frequency=108:duration={dur}",
    "-f", "lavfi", "-i", f"anoisesrc=d={dur}:c=brown:r=44100:a=0.08",
    "-filter_complex",
    "[0:a]volume=0.20,lowpass=f=1200[a0];"
    "[1:a]volume=0.25,lowpass=f=800[a1];"
    "[2:a]volume=0.35[a2];"
    "[3:a]lowpass=f=2500,volume=0.30[rain];"
    "[a0][a1][a2][rain]amix=inputs=4:dropout_transition=2,"
    "aecho=0.8:0.88:60:0.4,"
    f"afade=t=in:ss=0:d=1,afade=t=out:st={dur-1.5}:d=1.5",
    "-c:a", "pcm_s16le",
    str(TEMP_AUDIO)
]
subprocess.run(cmd_audio, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

print("⚡ Сведение видео и нового саундтрека...")
cmd_mux = [
    "ffmpeg", "-y",
    "-i", str(RAW_VIDEO),
    "-i", str(TEMP_AUDIO),
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-shortest",
    str(FINAL_VIDEO)
]
subprocess.run(cmd_mux, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

print("📡 Отправка обновленного ролика в Telegram...")
caption = (
    "📻 <b>РАДИО-102 | АТМОСФЕРНЫЙ ЭФИР (432 Гц)</b>\n"
    "<i>Теплый аналоговый саунд-дизайн • ТЧ-20 Костанай</i>\n\n"
    "⚡️ Мажорный резонанс • Дождь • Без синтетического гула"
)

url = f"https://api.telegram.org/bot{TG_TOKEN}/sendVideo"
boundary = "----WebKitFormBoundaryAudioFix"
body = bytearray()
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n".encode())
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n".encode())
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"radio102_remix.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode())
body.extend(FINAL_VIDEO.read_bytes())
body.extend(f"\r\n--{boundary}--\r\n".encode())

req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
with urllib.request.urlopen(req, timeout=40) as resp:
    print("✅ Готово: обновленный ролик отправлен!")
