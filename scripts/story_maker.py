import sys
import time
import random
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
        print(f"[!] Ошибка команды:\n{res.stderr}")
        sys.exit(1)

def generate_offline_fallback_frame(dest_path: Path, scene_index: int):
    """Генерация кинематографичного геометрического фона локально через FFmpeg без интернета."""
    print(f"    [*] Включение автономного графического генератора FFmpeg...")
    colors = ["0x0a0a23", "0x1a0933", "0x001f3f", "0x111111"]
    bg_color = colors[scene_index % len(colors)]
    
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"color=c={bg_color}:s=720x1280:d=1",
        "-vf", "drawgrid=width=80:height=80:thickness=2:color=gold@0.3,format=yuv420p",
        "-frames:v", "1",
        str(dest_path)
    ]
    run_cmd(cmd)
    print(f"    [+] Автономный мастер-кадр создан: {dest_path}")

def fetch_image_with_fallback(prompt: str, dest_path: Path, scene_index: int):
    encoded = urllib.parse.quote(prompt)
    seed = random.randint(1000, 999999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=720&height=1280&seed={seed}&nologo=true"
    headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}

    print(f"    -> Запрос в облачную нейросеть...")
    try:
        res = requests.get(url, headers=headers, timeout=25)
        if res.status_code == 200 and len(res.content) > 2000:
            dest_path.write_bytes(res.content)
            print(f"    [+] Облачный кадр получен: {len(res.content)} байт")
            return
        else:
            print(f"    [!] Облачный шлюз ответил статусом {res.status_code}.")
    except Exception as e:
        print(f"    [!] Таймаут или ограничение облака: {e}")

    # При любой ошибке облака мгновенно подхватывает локальный автономный генератор
    generate_offline_fallback_frame(dest_path, scene_index)

def render_scene(index: int, prompt: str, text: str) -> Path:
    frame_path = MEDIA_DIR / f"scene_{index}.jpg"
    audio_path = MEDIA_DIR / f"scene_{index}.mp3"
    scene_mp4 = MEDIA_DIR / f"scene_{index}.mp4"

    if scene_mp4.exists() and scene_mp4.stat().st_size > 10000:
        print(f"[✓] Сцена {index} уже готова (взята из кэша).")
        return scene_mp4

    print(f"[+] Обработка сцены {index}:")
    fetch_image_with_fallback(prompt, frame_path, index)

    print(f"  [+] Сцена {index}: синтез речи...")
    run_cmd(["gtts-cli", text, "--lang", "ru", "--output", str(audio_path)])

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        capture_output=True, text=True
    )
    duration = float(probe.stdout.strip()) + 0.4
    frames = int(duration * 25)

    print(f"  [+] Сцена {index}: рендеринг ({duration:.1f} сек)...")
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(frame_path),
        "-i", str(audio_path),
        "-vf", f"zoompan=z='min(zoom+0.0015,1.2)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps=25",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(scene_mp4)
    ]
    run_cmd(ffmpeg_cmd)
    return scene_mp4

def compile_story(scenes: list, output_title: str):
    scene_files = []
    for i, (prompt, text) in enumerate(scenes, 1):
        scene_files.append(render_scene(i, prompt, text))

    print("[*] Склейка всех сцен в финальный фильм...")
    concat_list = MEDIA_DIR / "concat.txt"
    with open(concat_list, "w") as f:
        for sf in scene_files:
            f.write(f"file '{sf}'\n")

    final_video = MEDIA_DIR / f"{output_title}.mp4"
    run_cmd([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c", "copy",
        str(final_video)
    ])

    export_path = SD_OUT / f"{output_title}.mp4"
    run_cmd(["cp", str(final_video), str(export_path)])
    print(f"\n[✓] Финальный многосерийный ролик готов: {export_path}")

if __name__ == "__main__":
    story = [
        (
            "ancient stone monoliths glowing in dark forest, runes, mist, cinematic 8k",
            "В глубине веков скрыты знаки древнего счёта, неподвластные времени."
        ),
        (
            "futuristic digital matrix shattering into golden dust, sacred geometry, cybernetic",
            "Система иллюзий рушится, когда пробуждается истинное знание."
        )
    ]
    compile_story(story, "AntiBabylon_Story_1")
