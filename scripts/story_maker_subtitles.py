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
        print(f"[!] Ошибка:\n{res.stderr}")
        sys.exit(1)

def generate_offline_frame(dest_path: Path, index: int):
    colors = ["0x0a0c10", "0x161b22", "0x0d1117", "0x1f242c"]
    bg = colors[index % len(colors)]
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"color=c={bg}:s=720x1280:d=1",
        "-vf", "drawgrid=width=72:height=72:thickness=2:color=gold@0.25,format=yuv420p",
        "-frames:v", "1", str(dest_path)
    ]
    run_cmd(cmd)

def fetch_frame(prompt: str, dest_path: Path, index: int):
    encoded = urllib.parse.quote(prompt)
    seed = random.randint(1000, 999999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=720&height=1280&seed={seed}&nologo=true"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        res = requests.get(url, headers=headers, timeout=20)
        if res.status_code == 200 and len(res.content) > 2000:
            dest_path.write_bytes(res.content)
            print(f"    [+] Нейрокадр {index} загружен")
            return
    except Exception:
        pass
    print(f"    [*] Локальная графика для кадра {index}")
    generate_offline_frame(dest_path, index)

def render_scene_with_subtitles(index: int, prompt: str, text: str, short_caption: str) -> Path:
    frame_path = MEDIA_DIR / f"sub_scene_{index}.jpg"
    raw_voice = MEDIA_DIR / f"sub_voice_{index}.mp3"
    scene_mp4 = MEDIA_DIR / f"sub_scene_{index}.mp4"

    print(f"[+] Сцена {index}:")
    fetch_frame(prompt, frame_path, index)

    print(f"  [+] Синтез речи...")
    run_cmd(["gtts-cli", text, "--lang", "ru", "--output", str(raw_voice)])

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(raw_voice)],
        capture_output=True, text=True
    )
    duration = float(probe.stdout.strip()) + 0.4
    frames = int(duration * 25)

    print(f"  [+] Рендер видео + 432 Гц + субтитры ({duration:.1f} сек)...")
    
    # Экранирование текста субтитров для FFmpeg
    safe_caption = short_caption.replace(":", "\\:").replace("'", "")

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(frame_path),
        "-i", str(raw_voice),
        "-f", "lavfi", "-i", f"sine=frequency=432:duration={duration}",
        "-filter_complex",
        f"[0:v]zoompan=z='min(zoom+0.0015,1.2)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps=25,"
        f"drawtext=text='{safe_caption}':fontsize=36:fontcolor=white:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h-240:box=1:boxcolor=black@0.5:boxborderw=10[v];"
        f"[2:a]volume=0.12[tone];"
        f"[1:a][tone]amix=inputs=2:duration=first[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(scene_mp4)
    ]
    run_cmd(ffmpeg_cmd)
    return scene_mp4

def compile_project(scenes: list, title: str):
    scene_files = [render_scene_with_subtitles(i, p, t, c) for i, (p, t, c) in enumerate(scenes, 1)]

    concat_list = MEDIA_DIR / "concat_sub.txt"
    with open(concat_list, "w") as f:
        for sf in scene_files:
            f.write(f"file '{sf}'\n")

    final_video = MEDIA_DIR / f"{title}.mp4"
    run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(final_video)])

    dest = SD_OUT / f"{title}.mp4"
    run_cmd(["cp", str(final_video), str(dest)])
    print(f"\n[✓] Ролик с субтитрами и 432 Гц готов: {dest}")

if __name__ == "__main__":
    story = [
        (
            "Cymatics sacred geometry resonant waves golden light 8k",
            "Радио сто два. Исходная волна четыреста тридцать два герца.",
            "РАДИО-102 | 432 Гц"
        ),
        (
            "Digital pyramid matrix glowing neon cybernetic sacred symbols",
            "Единый закон счёта и меры пробуждает внутреннюю силу.",
            "ЗАКОН ЕДИНОЙ МЕРЫ"
        )
    ]
    compile_project(story, "Radio102_Subtitles_432Hz")
