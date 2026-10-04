import os
import sys
import subprocess
import urllib.parse
from pathlib import Path
import requests

BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
SD_OUT = Path("/sdcard/Download")

def run_cmd(cmd: list):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[!] Ошибка команды: {' '.join(cmd)}\n{res.stderr}")
        sys.exit(1)

def build_clip(prompt: str, voice_text: str, clip_name: str = "clip"):
    frame_path = MEDIA_DIR / f"{clip_name}_frame.jpg"
    audio_path = MEDIA_DIR / f"{clip_name}_audio.mp3"
    final_mp4 = MEDIA_DIR / f"{clip_name}_final.mp4"

    print(f"[1/3] Генерация кадра: {prompt[:35]}...")
    encoded = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=720&height=1280&nologo=true"
    headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}

    res = requests.get(url, headers=headers, timeout=90)
    res.raise_for_status()
    frame_path.write_bytes(res.content)

    print(f"[2/3] Синтез речи...")
    run_cmd(["gtts-cli", voice_text, "--lang", "ru", "--output", str(audio_path)])

    # Вычисляем точную длительность озвучки
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        capture_output=True, text=True
    )
    duration = float(probe.stdout.strip()) + 0.5
    frames_count = int(duration * 25)

    print(f"[3/3] Однопроходный рендеринг видео ({duration:.1f} сек)...")
    # Оптимизированный фильтр: без 8K-буфера, рендер видео и сведение звука в один шаг
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(frame_path),
        "-i", str(audio_path),
        "-vf", f"zoompan=z='min(zoom+0.0015,1.2)':d={frames_count}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps=25",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(final_mp4)
    ]
    run_cmd(ffmpeg_cmd)

    dest_file = SD_OUT / f"{clip_name}_final.mp4"
    run_cmd(["cp", str(final_mp4), str(dest_file)])
    print(f"[+] Успешно! Файл в галерее: {dest_file}")

if __name__ == "__main__":
    p = "Ancient mystical temple in dense neon jungle, glowing hieroglyphs, cinematic lighting, 8k"
    t = "Древний храм хранит память о цивилизациях, забывших истинный исток."
    build_clip(p, t, "temple")
