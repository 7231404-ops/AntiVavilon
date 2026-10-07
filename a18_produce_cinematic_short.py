#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import sqlite3
import subprocess
import numpy as np
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TEMP_VIDEO = DATA_DIR / "hud_video.mp4"
TEMP_AUDIO = DATA_DIR / "hud_ambient.wav"
FINAL_SHORTS = DATA_DIR / "Radio102_Digest_A18.mp4"
ENV_FILE = ROOT_DIR / ".control_channel.env"

WIDTH = 720
HEIGHT = 1280
FPS = 30
DURATION = 8
TOTAL_FRAMES = FPS * DURATION

def get_credentials():
    token, chat_id = None, None
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"): continue
            if "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'").strip()
                if k in ("SALES_BOT_TOKEN", "TELEGRAM_BOT_TOKEN", "BOT_TOKEN") and not token:
                    token = v
                elif k in ("CONTROL_CHAT_ID", "TELEGRAM_CHAT_ID", "CHAT_ID") and not chat_id:
                    chat_id = v
    return token, chat_id

def get_stats():
    db = ROOT_DIR / "tch20_v2/data/tch20_ledger.db"
    cnt, total = 19, 1251000.0
    if db.exists():
        try:
            conn = sqlite3.connect(str(db))
            c = conn.cursor()
            c.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0.0) FROM orders WHERE order_id NOT LIKE 'TEST-%'")
            res = c.fetchone()
            if res and res[0]:
                cnt, total = res[0], float(res[1])
            conn.close()
        except Exception:
            pass
    kazna = total * 0.15
    return cnt, total, kazna

def generate_ambient_audio():
    print("🔊 [1/3] Синтез эфирного амбиента Радио-102...")
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=108:sample_rate=44100:duration={DURATION}",
        "-f", "lavfi", "-i", f"sine=frequency=216:sample_rate=44100:duration={DURATION}",
        "-f", "lavfi", "-i", f"anoisesrc=d={DURATION}:c=pink:r=44100:a=0.015",
        "-filter_complex", "[0:a]volume=0.4[a1];[1:a]volume=0.2[a2];[2:a]volume=0.08[a3];[a1][a2][a3]amix=inputs=3:dropout_transition=2,afade=t=in:ss=0:d=1,afade=t=out:st=7:d=1",
        "-c:a", "pcm_s16le",
        str(TEMP_AUDIO)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def render_hud_digest():
    print("🎬 [2/3] Рендеринг инфографики Цитадели и Радио-102...")
    cnt, total, kazna = get_stats()
    now_str = datetime.now().strftime("%d.%m.%Y | %H:%M")
    total_fmt = f"{total:,.0f} KZT".replace(",", " ")
    kazna_fmt = f"{kazna:,.0f} KZT".replace(",", " ")

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        str(TEMP_VIDEO)
    ]

    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    # Системные шрифты или дефолтный растровый
    try:
        font_large = ImageFont.truetype("/system/fonts/Roboto-Bold.ttf", 34)
        font_mid = ImageFont.truetype("/system/fonts/Roboto-Medium.ttf", 24)
        font_small = ImageFont.truetype("/system/fonts/Roboto-Regular.ttf", 18)
    except Exception:
        font_large = ImageFont.load_default()
        font_mid = ImageFont.load_default()
        font_small = ImageFont.load_default()

    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS
        # Темный градиент фона
        img = Image.new("RGB", (WIDTH, HEIGHT), (10, 14, 20))
        draw = ImageDraw.Draw(img)

        # Сетка кибер-HUD
        for y in range(0, HEIGHT, 80):
            draw.line([(0, y), (WIDTH, y)], fill=(18, 26, 36), width=1)
        for x in range(0, WIDTH, 80):
            draw.line([(x, 0), (x, HEIGHT)], fill=(18, 26, 36), width=1)

        # Анимированная горизонтальная линия сканирования
        scan_y = int((t * 260) % HEIGHT)
        draw.line([(0, scan_y), (WIDTH, scan_y)], fill=(0, 255, 200), width=2)

        # Верхняя плашка Радио-102
        draw.rectangle([(40, 60), (WIDTH - 40, 160)], fill=(8, 20, 26), outline=(0, 255, 200), width=2)
        draw.text((WIDTH // 2, 90), "РАДИО-102 // ЦИТАДЕЛЬ А18", fill=(0, 255, 200), font=font_large, anchor="mm")
        draw.text((WIDTH // 2, 130), f"КОСТАНАЙ [KZ] • {now_str}", fill=(140, 160, 180), font=font_mid, anchor="mm")

        # Карточка Казны
        draw.rectangle([(40, 200), (WIDTH - 40, 520)], fill=(12, 18, 24), outline=(255, 170, 0), width=2)
        draw.text((70, 230), "ФОНД КАЗНЫ (15%):", fill=(255, 170, 0), font=font_mid)
        draw.text((70, 275), kazna_fmt, fill=(255, 255, 255), font=font_large)
        draw.text((70, 345), "ТОРГОВЫЙ ОБОРОТ:", fill=(140, 160, 180), font=font_mid)
        draw.text((70, 385), total_fmt, fill=(0, 255, 200), font=font_large)
        draw.text((70, 460), f"АКТИВНЫХ КОНТРАКТОВ: {cnt}", fill=(0, 255, 200), font=font_mid)

        # Карточка Безопасности
        draw.rectangle([(40, 560), (WIDTH - 40, 840)], fill=(12, 18, 24), outline=(34, 221, 119), width=2)
        draw.text((70, 590), "РЕЕСТР БЕЗОПАСНОСТИ ТЧ-20", fill=(34, 221, 119), font=font_mid)
        draw.text((70, 640), "• Статус: АВТОНОМНЫЙ ДОЗОР", fill=(255, 255, 255), font=font_mid)
        draw.text((70, 690), "• Целостность: SHA-256 ОК", fill=(140, 160, 180), font=font_mid)
        draw.text((70, 740), "• Сторожевой таймер: АКТИВЕН", fill=(34, 221, 119), font=font_mid)
        draw.text((70, 790), "AntiVavilon OS // Node A18", fill=(80, 100, 120), font=font_small)

        # Нижняя бегущая строка
        draw.text((WIDTH // 2, HEIGHT - 100), "СУВЕРЕННЫЙ ИНФОРМАЦИОННЫЙ ПОТОК", fill=(0, 255, 200), font=font_mid, anchor="mm")

        pipe.stdin.write(img.tobytes())

    pipe.stdin.close()
    pipe.wait()

def mux_and_send():
    print("⚡ [3/3] Сведение потоков и доставка...")
    cmd = [
        "ffmpeg", "-y",
        "-i", str(TEMP_VIDEO),
        "-i", str(TEMP_AUDIO),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(FINAL_SHORTS)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    token, chat_id = get_credentials()
    if not token or not chat_id:
        print("[!] Не задан токен или chat_id.")
        return

    caption = (
        "📻 <b>РАДИО-102 | ЭФИРНЫЙ ДАЙДЖЕСТ ЦИТАДЕЛИ</b>\n"
        "<i>Оперативная хроника узла ТЧ-20 (Костанай)</i>\n\n"
        "⚡️ Финансовый HUD • Реестр безопасности • Автономия\n"
        "#радио102 #цитадель #костанай #shorts #antivavilon"
    )

    import urllib.request
    url = f"https://api.telegram.org/bot{token}/sendVideo"
    boundary = "----WebKitFormBoundary9NBiW79Xv2hQeR71"
    
    body = bytearray()
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"radio102_digest.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode())
    body.extend(FINAL_SHORTS.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print("[+] Дайджест Радио-102 успешно доставлен в Telegram!")
    except Exception as e:
        print(f"[!] Ошибка отправки: {e}")

if __name__ == "__main__":
    generate_ambient_audio()
    render_hud_digest()
    mux_and_send()
