#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import math
import subprocess
import requests
import numpy as np
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
TEMP_VIDEO = ROOT_DIR / "data/temp_crt_visual.mp4"
TEMP_AUDIO = ROOT_DIR / "data/temp_binaural.wav"
FINAL_SHORTS = ROOT_DIR / "data/Lissajous_Resonance_Shorts.mp4"
ENV_FILE = ROOT_DIR / ".control_channel.env"

BOT_TOKEN = None
CHAT_ID = None

if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'").strip()
            if k in ("SALES_BOT_TOKEN", "TELEGRAM_BOT_TOKEN", "BOT_TOKEN") and not BOT_TOKEN:
                BOT_TOKEN = v
            elif k in ("CONTROL_CHAT_ID", "TELEGRAM_CHAT_ID", "CHAT_ID") and not CHAT_ID:
                CHAT_ID = v

if not BOT_TOKEN:
    BOT_TOKEN = "REDACTED_TG_TOKEN"
if not CHAT_ID:
    CHAT_ID = "1853566764"
# Вертикальный формат 720x1280 (быстрый рендер на чипе смартфона)
WIDTH = 720
HEIGHT = 1280
FPS = 30
DURATION = 7  # Ровно 7 секунд — идеальная гипнотическая петля (loop)
TOTAL_FRAMES = FPS * DURATION

def render_crt_visual():
    print("⚡ [1/3] Синтез CRT-оптики: свечение люминофора P31 и затухание следа...")
    
    ffmpeg_video_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        str(TEMP_VIDEO)
    ]

    proc = subprocess.Popen(ffmpeg_video_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    # Буфер люминофора с плавающей точкой для реалистичного затухания
    phosphor_canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    
    cx, cy = WIDTH // 2, HEIGHT // 2
    scale_x = WIDTH * 0.36
    scale_y = WIDTH * 0.36
    points = 4000

    for frame in range(TOTAL_FRAMES):
        t = frame / TOTAL_FRAMES
        # Затухание предыдущего кадра (persistence decay) — 86% яркости
        phosphor_canvas *= 0.86

        # Сетка шкалы осциллографа (Reticle) — темно-зелёная
        grid_mask = np.zeros((HEIGHT, WIDTH), dtype=bool)
        grid_mask[cy - 300:cy + 301:60, cx - 240:cx + 241] = True
        grid_mask[cy - 300:cy + 301, cx - 240:cx + 241:60] = True
        phosphor_canvas[grid_mask, 1] = np.maximum(phosphor_canvas[grid_mask, 1], 25.0)

        # Фазовый сдвиг 2*PI для бесшовного зацикливания
        delta = 2 * np.pi * t
        theta = np.linspace(0, 2 * np.pi * 3, points)
        
        # Гармонический резонанс Лиссажу 3:4 с динамическим микро-дрейфом
        freq_x = 3.0
        freq_y = 4.0
        
        x = (cx + scale_x * np.sin(freq_x * theta + delta)).astype(int)
        y = (cy + scale_y * np.sin(freq_y * theta)).astype(int)

        valid = (x >= 1) & (x < WIDTH - 1) & (y >= 1) & (y < HEIGHT - 1)
        xv = x[valid]
        yv = y[valid]

        # Ядро луча — сверхъяркий белый/бирюзовый
        phosphor_canvas[yv, xv, 0] = np.minimum(phosphor_canvas[yv, xv, 0] + 180, 255)
        phosphor_canvas[yv, xv, 1] = 255.0
        phosphor_canvas[yv, xv, 2] = np.minimum(phosphor_canvas[yv, xv, 2] + 200, 255)

        # Ореол свечения вокруг луча (Bloom / Halation)
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            phosphor_canvas[yv + dy, xv + dx, 1] = np.minimum(phosphor_canvas[yv + dy, xv + dx, 1] + 90, 255)

        # Рендерим кадр
        frame_bytes = np.clip(phosphor_canvas, 0, 255).astype(np.uint8).tobytes()
        proc.stdin.write(frame_bytes)

        if frame % 45 == 0:
            print(f"   Прогресс графики: {int((frame / TOTAL_FRAMES) * 100)}%")

    proc.stdin.close()
    proc.wait()
    print("✅ Графический ряд готов!")

def synthesize_binaural_audio():
    print("🔊 [2/3] Синтез аналогового бинаурального звука (54Hz / 58Hz саб-бас + 432Hz резонанс)...")
    # Генерируем стерео-бас: левый 54Hz, правый 58Hz (разница 4Hz = тета-ритм) + обертон 432Hz
    filter_expr = (
        f"aevalsrc=sin(2*PI*54*t)*0.6+sin(2*PI*432*t)*0.08:s=48000:d={DURATION}[l];"
        f"aevalsrc=sin(2*PI*58*t)*0.6+sin(2*PI*432*t)*0.08:s=48000:d={DURATION}[r];"
        f"[l][r]amerge=inputs=2,volume=1.2"
    )
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", filter_expr,
        "-c:a", "pcm_s16le",
        str(TEMP_AUDIO)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ Аудиодорожка синтезирована!")

def assemble_final_shorts():
    print("🎬 [3/3] Сведение видео, звука и наложение хук-типографики...")
    
    # Текстовые плашки: хук вверху и технический маркер внизу
    txt_top = "drawtext=text='4Hz BINAURAL RESONANCE':fontcolor=0x00FF88:fontsize=32:x=(w-text_w)/2:y=180:box=1:boxcolor=0x000000@0.7:boxborderw=10"
    txt_sub = "drawtext=text='WEAR HEADPHONES [3\\:4 PHASE]':fontcolor=0xFFFFFF:fontsize=22:x=(w-text_w)/2:y=230"
    txt_bottom = "drawtext=text='AntiVavilon OS // CRT-ENGINE':fontcolor=0x448855:fontsize=20:x=(w-text_w)/2:y=h-160"

    cmd = [
        "ffmpeg", "-y",
        "-i", str(TEMP_VIDEO),
        "-i", str(TEMP_AUDIO),
        "-vf", f"{txt_top},{txt_sub},{txt_bottom}",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "19",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(FINAL_SHORTS)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Очистка временных файлов
    if TEMP_VIDEO.exists(): TEMP_VIDEO.unlink()
    if TEMP_AUDIO.exists(): TEMP_AUDIO.unlink()
    print("🔥 Финальный виральный Shorts собран!")

def upload():
    if not CHAT_ID:
        print("⚠️ Ошибка: TELEGRAM_CHAT_ID не найден в .control_channel.env")
        return
        
    print(f"📡 Выгрузка в Telegram-канал ({CHAT_ID})...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
    
    caption = (
        "⚡ **Lissajous CRT Resonance (3:4)**\n\n"
        "🎧 **Слушать строго в наушниках!**\n"
        "Синтезировано бинауральное биение 4 Гц (54 Гц / 58 Гц) на несущей частоте 432 Гц.\n"
        "Оптика: ЭЛТ-трубка с инерционным затуханием фосфора P31.\n\n"
        "⚙️ *100% On-Device синтез прямо в Termux на AntiVavilon OS.*\n\n"
        "#resonance #binaural #shorts #physics #crt #math"
    )

    with open(FINAL_SHORTS, "rb") as f:
        resp = requests.post(
            url,
            data={"chat_id": CHAT_ID, "caption": caption, "parse_mode": "Markdown", "supports_streaming": True},
            files={"video": f},
            timeout=120
        )

    if resp.status_code == 200:
        print("🚀 УСПЕХ: Видео отправлено в Telegram!")
    else:
        print(f"❌ Ошибка выгрузки: {resp.text}")

if __name__ == "__main__":
    render_crt_visual()
    synthesize_binaural_audio()
    assemble_final_shorts()
    upload()
