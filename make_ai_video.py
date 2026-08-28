import subprocess
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
OUTPUTS_DIR = BASE_DIR / "outputs"
VIDEO_DIR = BASE_DIR / "video_clips"
AUDIO_DIR = BASE_DIR / "audio_tracks"

scenes = ["scene_01", "scene_02", "scene_03", "scene_04", "scene_05", "scene_06", "final"]

print("[*] Финальная склейка анимированных видеоклипов и озвучки...")

# Список для ffmpeg concat
concat_list = VIDEO_DIR / "list.txt"
with open(concat_list, "w", encoding="utf-8") as f:
    for scene in scenes:
        f.write(f"file '{(VIDEO_DIR / f'{scene}.mp4').resolve()}'\n")

v_merged = AUDIO_DIR / "v_merged.mp3"
final_video = OUTPUTS_DIR / "AntiVavilon_ANIMATED.mp4"

# Монтаж: склейка реальных ИИ-видео + дорожка голоса и саундтрека
cmd = [
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", str(concat_list),
    "-i", str(v_merged),
    "-filter_complex", "[0:v]scale=1280:720,fps=25[v];[1:a]apad[a]",
    "-map", "[v]",
    "-map", "[a]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
    "-shortest",
    str(final_video)
]

res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"\n[OK] АНИМИРОВАННЫЙ ФИЛЬМ ГОТОВ: {final_video}")
    os.system(f"cp {final_video} /sdcard/Download/ 2>/dev/null || true")
    print("[+] Экспортирован в /sdcard/Download/AntiVavilon_ANIMATED.mp4")
else:
    print(f"[!] Ошибка ffmpeg: {res.stderr}")
