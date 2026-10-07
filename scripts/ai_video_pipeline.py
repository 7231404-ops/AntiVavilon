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
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ENV_FILE = BASE_DIR / ".control_channel.env"
FINAL_VIDEO = DATA_DIR / "ai_radio102_short.mp4"
TEMP_AI_VIDEO = DATA_DIR / "raw_ai_clip.mp4"
TEMP_AUDIO = DATA_DIR / "radio102_soundtrack.wav"

def load_env():
    conf = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                conf[k.strip()] = v.strip().strip('"\'').strip()
    return conf

conf = load_env()
REPLICATE_API_TOKEN = conf.get("REPLICATE_API_TOKEN", "")
TG_TOKEN = conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT_ID = conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID", "")

def generate_ambient_audio():
    print("🔊 [1/4] Подготовка эфирного звука (Радио-102, 432 Гц)...")
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "sine=frequency=432:sample_rate=44100:duration=6",
        "-f", "lavfi", "-i", "sine=frequency=108:sample_rate=44100:duration=6",
        "-f", "lavfi", "-i", "anoisesrc=d=6:c=pink:r=44100:a=0.012",
        "-filter_complex", "[0:a]volume=0.3[a1];[1:a]volume=0.4[a2];[2:a]volume=0.1[a3];[a1][a2][a3]amix=inputs=3:dropout_transition=2,afade=t=in:ss=0:d=1,afade=t=out:st=5:d=1",
        "-c:a", "pcm_s16le",
        str(TEMP_AUDIO)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def request_ai_video(prompt_text: str):
    print("🎬 [2/4] Заказ генерации видео в облачной нейросети...")
    if not REPLICATE_API_TOKEN:
        print("\n[!] ОШИБКА: Не задан REPLICATE_API_TOKEN в .control_channel.env!")
        print("Получите бесплатный токен на https://replicate.com и добавьте строку:")
        print('REPLICATE_API_TOKEN="r8_..." в ~/AntiVavilon/.control_channel.env\n')
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {REPLICATE_API_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "input": {
            "prompt": prompt_text,
            "prompt_optimizer": True
        }
    }

    url = "https://api.replicate.com/v1/models/minimax/video-01/predictions"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            pred_id = data["id"]
    except urllib.error.HTTPError as e:
        print(f"[!] Ошибка API Replicate: {e.read().decode('utf-8')}")
        sys.exit(1)

    print(f"   Задача принята (ID: {pred_id}). Ожидание рендеринга...")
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
                print(f"[!] Рендеринг отменён: {p_data.get('error')}")
                sys.exit(1)

    print("✅ Видео сгенерировано! Скачивание...")
    urllib.request.urlretrieve(video_url, str(TEMP_AI_VIDEO))

def mux_and_deliver():
    print("⚡ [3/4] Сведение AI-видеоряда со звуком 432 Гц...")
    cmd = [
        "ffmpeg", "-y",
        "-i", str(TEMP_AI_VIDEO),
        "-i", str(TEMP_AUDIO),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        str(FINAL_VIDEO)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print("📡 [4/4] Отправка AI-Shorts в Telegram...")
    caption = (
        "📻 <b>РАДИО-102 | НЕЙРО-ЭФИР (432 Гц)</b>\n"
        "<i>Кинематографический промо-релиз • ТЧ-20 Костанай</i>\n\n"
        "⚡️ AI Video Engine • Автономный синтез Цитадели A18\n"
        "#радио102 #костанай #ai #shorts #antivavilon"
    )

    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendVideo"
    boundary = "----WebKitFormBoundaryAIClipA18"
    body = bytearray()
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"ai_radio102.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode())
    body.extend(FINAL_VIDEO.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        print("🚀 УСПЕХ: Полноценное AI-видео доставлено в Telegram!")

if __name__ == "__main__":
    prompt = (
        "Cinematic vertical shot, retro-futuristic radio broadcast station in a rainy northern city at dusk, "
        "neon turquoise and amber lighting, radio tower emitting subtle energetic waves into twilight sky, "
        "atmospheric mist, shallow depth of field, photorealistic 8k, cinematic camera glide"
    )
    generate_ambient_audio()
    request_ai_video(prompt)
    mux_and_deliver()
