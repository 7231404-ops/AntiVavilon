#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import json
import urllib.request
import urllib.error
import subprocess
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ENV_FILE = BASE_DIR / ".control_channel.env"
RAW_VIDEO = DATA_DIR / "new_radio102_clip.mp4"
BGM_AUDIO = DATA_DIR / "lofi_beat.ogg"
FINAL_VIDEO = DATA_DIR / "Radio102_Cinematic_New.mp4"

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
REPLICATE_API_TOKEN = conf.get("REPLICATE_API_TOKEN", "")
TG_TOKEN = conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT_ID = conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID", "")

def fetch_real_music():
    print("🎵 [1/4] Загрузка лицензионного студийного Lo-Fi трека...")
    # Официальный endpoint перенаправления Wikimedia Commons
    audio_url = "https://commons.wikimedia.org/wiki/Special:FilePath/Study_And_Relax_by_Kevin_MacLeod.ogg"
    req = urllib.request.Request(audio_url, headers={"User-Agent": "CitadelA18Bot/1.0 (Termux Kostanay)"})
    with urllib.request.urlopen(req) as resp, open(BGM_AUDIO, "wb") as out:
        out.write(resp.read())
    print(f"   [+] Аудиофайл сохранен ({BGM_AUDIO.stat().st_size // 1024} КБ)")

def generate_ai_video():
    print("🎬 [2/4] Заказ кино-футажа в облачной нейросети...")
    prompt = (
        "Cinematic vertical shot 9:16. Cozy cyberpunk radio broadcasting station in Kostanay, "
        "mixing console with warm glowing VU meters, rain falling on panoramic window overlooking city lights, "
        "morning fog, vintage microphone close up, shallow depth of field, 8k resolution, cinematic lighting"
    )

    headers = {
        "Authorization": f"Bearer {REPLICATE_API_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "input": {
            "prompt": prompt,
            "prompt_optimizer": True
        }
    }
    url = "https://api.replicate.com/v1/models/minimax/video-01/predictions"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)

    with urllib.request.urlopen(req, timeout=30) as resp:
        pred_id = json.loads(resp.read().decode("utf-8"))["id"]

    print(f"   Кластер рендерит видео (ID: {pred_id}). Ожидание...")
    poll_url = f"https://api.replicate.com/v1/predictions/{pred_id}"
    while True:
        time.sleep(5)
        p_req = urllib.request.Request(poll_url, headers=headers)
        with urllib.request.urlopen(p_req) as p_resp:
            p_data = json.loads(p_resp.read().decode("utf-8"))
            status = p_data.get("status")
            print(f"   Статус: {status}...")
            if status == "succeeded":
                video_url = p_data["output"]
                break
            elif status in ("failed", "canceled"):
                print(f"[!] Ошибка: {p_data.get('error')}")
                sys.exit(1)

    print("📥 Скачивание готового видеоряда...")
    urllib.request.urlretrieve(video_url, str(RAW_VIDEO))

def mux_sound_and_video():
    print("⚡ [3/4] Сведение видео с музыкой и фейдом...")
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(RAW_VIDEO)
    ]).decode().strip()
    dur = float(probe or "6.0")

    cmd = [
        "ffmpeg", "-y",
        "-i", str(RAW_VIDEO),
        "-ss", "00:00:05", "-i", str(BGM_AUDIO),
        "-filter_complex", f"[1:a]afade=t=in:ss=0:d=1,afade=t=out:st={dur-1.5}:d=1.5,volume=0.9[a]",
        "-map", "0:v:0",
        "-map", "[a]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "256k",
        "-t", str(dur),
        str(FINAL_VIDEO)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def push_telegram():
    print("📡 [4/4] Отправка нового видео в Telegram...")
    caption = (
        "📻 <b>РАДИО-102 | УТРЕННИЙ ЭФИР</b>\n"
        "<i>Студия ТЧ-20 • Костанай</i>\n\n"
        "✨ Настоящий ламповый Lo-Fi саунд • Кинематографичный вид\n"
        "#радио102 #костанай #lofi #shorts #цитадель"
    )

    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendVideo"
    boundary = "----WebKitFormBoundaryNewProdA18"
    body = bytearray()
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"radio102_lofi.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode())
    body.extend(FINAL_VIDEO.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        print("🚀 УСПЕХ: Новый ролик с нормальной музыкой отправлен в канал!")

if __name__ == "__main__":
    fetch_real_music()
    generate_ai_video()
    mux_sound_and_video()
    push_telegram()
