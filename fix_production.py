import subprocess
import os
from pathlib import Path

VIDEO_DIR = Path("video_clips")
OUTPUTS_DIR = Path("outputs")
AUDIO_DIR = Path("audio_tracks")
scenes = ["scene_01", "scene_02", "scene_03", "scene_04", "scene_05", "scene_06", "final"]

print("[*] Нормализация видеоклипов...")

normalized_clips = []
for scene in scenes:
    raw = VIDEO_DIR / f"{scene}.mp4"
    norm = VIDEO_DIR / f"{scene}_norm.mp4"
    
    # Жесткое приведение к стандарту
    cmd = [
        "ffmpeg", "-y", "-i", str(raw),
        "-vf", "scale=1280:720,fps=25,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "baseline", "-level", "3.0",
        "-an", # убираем звук из клипов, мы его наложим позже
        str(norm)
    ]
    subprocess.run(cmd, capture_output=True)
    normalized_clips.append(norm)
    print(f"  [+] Нормализован: {scene}")

# Склейка нормализованных
list_file = VIDEO_DIR / "final_list.txt"
with open(list_file, "w") as f:
    for c in normalized_clips:
        f.write(f"file '{c.resolve()}'\n")

merged_video = OUTPUTS_DIR / "temp_merged.mp4"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(merged_video)], capture_output=True)

# Сведение с голосом
final_video = OUTPUTS_DIR / "AntiVavilon_FIXED.mp4"
v_merged = AUDIO_DIR / "v_merged.mp3"

cmd_final = [
    "ffmpeg", "-y", "-i", str(merged_video), "-i", str(v_merged),
    "-filter_complex", "[1:a]apad[a]",
    "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    "-shortest", str(final_video)
]

if subprocess.run(cmd_final).returncode == 0:
    print(f"\n[OK] ФИЛЬМ ИСПРАВЛЕН: {final_video}")
    os.system(f"cp {final_video} /sdcard/Download/ 2>/dev/null || true")
