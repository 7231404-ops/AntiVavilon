#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
import requests
import wave
import numpy as np
from pathlib import Path
from gtts import gTTS
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

VOICE_FILE = DATA_DIR / "voice_narrator.mp3"
MUSIC_FILE = DATA_DIR / "ambient_music.wav"
OVERLAY_IMG = DATA_DIR / "text_overlay.png"
FINAL_VIDEO = DATA_DIR / "Cinematic_Viral_Short.mp4"

BOT_TOKEN = "REDACTED_TG_TOKEN"
CHAT_ID = "1853566764"

WIDTH = 720
HEIGHT = 1280
FPS = 30

SCRIPT_TEXT = (
    "Костанай, это Радио сто два на частоте четыреста тридцать два герца. "
    "Автономный узел суверенитета Анти Вавилон работает прямо на смартфоне. "
    "Связь без посредников, казна под контролем и чистый природный резонанс. "
    "Подключайся к эфиру и забирай ядро автоматизации в описании."
)

def step1_generate_voice():
    if not VOICE_FILE.exists():
        print("🎙️ [1/4] Генерация дикторского голоса...")
        tts = gTTS(text=SCRIPT_TEXT, lang="ru", slow=False)
        tts.save(str(VOICE_FILE))
        print("✅ Голосовая дорожка готова!")
    else:
        print("🎙️ [1/4] Голосовая дорожка уже есть.")

def get_audio_duration(file_path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(file_path)],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())

def step2_generate_ambient_music(duration):
    print("🎵 [2/4] Синтез кинематографичного саундтрека...")
    sample_rate = 44100
    total_samples = int(sample_rate * (duration + 1.0))
    t = np.linspace(0, duration + 1.0, total_samples, endpoint=False)

    synth = (
        0.35 * np.sin(2 * np.pi * 55.0 * t) +
        0.20 * np.sin(2 * np.pi * 110.0 * t) +
        0.15 * np.sin(2 * np.pi * 164.81 * t) +
        0.10 * np.sin(2 * np.pi * 220.0 * t)
    )
    noise = np.random.normal(0, 0.015, total_samples)
    audio = synth + noise

    fade_len = int(sample_rate * 0.5)
    audio[:fade_len] *= np.linspace(0, 1, fade_len)
    audio[-fade_len:] *= np.linspace(1, 0, fade_len)

    audio_int16 = np.int16(audio / np.max(np.abs(audio)) * 26000)

    with wave.open(str(MUSIC_FILE), "w") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(audio_int16.tobytes())
    print("✅ Музыкальная подложка готова!")

def create_overlay_image():
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Верхний заголовок
    draw.rectangle([(80, 160), (WIDTH - 80, 260)], fill=(0, 0, 0, 200), outline=(0, 255, 136, 255), width=2)
    draw.text((WIDTH // 2, 195), "NEURO-RESONANCE", fill=(0, 255, 136), anchor="mm")
    draw.text((WIDTH // 2, 230), "СИНХРОНИЗАЦИЯ ПОЛУШАРИЙ", fill=(255, 255, 255), anchor="mm")

    # Нижний CTA
    draw.rectangle([(100, 1100), (WIDTH - 100, 1160)], fill=(0, 0, 0, 180), outline=(136, 238, 255, 200), width=1)
    draw.text((WIDTH // 2, 1130), "СЛУШАЙ В НАУШНИКАХ", fill=(136, 238, 255), anchor="mm")

    img.save(str(OVERLAY_IMG))

def step3_render_cinematic_video(duration):
    print("🎬 [3/4] Рендер видеоряда и сведение в FFmpeg...")
    create_overlay_image()

    filter_complex = (
        "[1:a]volume=0.25[bg];"
        "[0:a][bg]amix=inputs=2:duration=first[mixed_raw];"
        "[mixed_raw]asplit=2[a_vis][a_out];"
        f"color=c=0x06080d:s={WIDTH}x{HEIGHT}:d={duration}:r={FPS}[base];"
        "[a_vis]showwaves=s=640x360:mode=cline:colors=0x00FF88:scale=cbrt[wave];"
        "[base][wave]overlay=(W-w)/2:(H-h)/2[base_with_wave];"
        "[base_with_wave][2:v]overlay=0:0[v_out]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(VOICE_FILE),
        "-i", str(MUSIC_FILE),
        "-loop", "1", "-i", str(OVERLAY_IMG),
        "-filter_complex", filter_complex,
        "-map", "[v_out]",
        "-map", "[a_out]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", str(duration),
        str(FINAL_VIDEO)
    ]
    subprocess.run(cmd, check=True)
    print("🔥 Готово!")

def step4_upload_to_tg():
    print(f"📡 [4/4] Отправка в Telegram ({CHAT_ID})...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
    caption = "🎙 **Cinematic Shorts**\n\nДикторская озвучка, эмбиент-саундтрек и спектральная волна."

    with open(FINAL_VIDEO, "rb") as f:
        resp = requests.post(
            url,
            data={"chat_id": CHAT_ID, "caption": caption, "parse_mode": "Markdown", "supports_streaming": True},
            files={"video": f},
            timeout=120
        )
    if resp.json().get("ok"):
        print("🚀 Успешно выгружено в Telegram!")
    else:
        print(f"❌ Ошибка выгрузки: {resp.text}")

if __name__ == "__main__":
    step1_generate_voice()
    dur = get_audio_duration(VOICE_FILE)
    step2_generate_ambient_music(dur)
    step3_render_cinematic_video(dur)
    step4_upload_to_tg()
