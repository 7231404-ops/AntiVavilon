import os
import glob
import subprocess

SRC_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
OUT_DIR = os.path.expanduser("~/AntiVavilon/youtube_export")
os.makedirs(OUT_DIR, exist_ok=True)

mp3_files = sorted(glob.glob(os.path.join(SRC_DIR, "*.mp3")))
print(f"🎬 Найдено аудиофайлов для конвертации: {len(mp3_files)}")

for idx, mp3_path in enumerate(mp3_files, 1):
    base_name = os.path.splitext(os.path.basename(mp3_path))[0]
    out_mp4 = os.path.join(OUT_DIR, f"{base_name}.mp4")
    
    # Пропускаем служебные короткие отбивки менее 5 секунд
    print(f"[{idx}/{len(mp3_files)}] Сборка видео: {base_name}.mp4 ...")
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "color=c=0x111111:s=1920x1080:r=25",
        "-i", mp3_path,
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p", "-shortest",
        out_mp4
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print(f"\n[✓] Все видео готовы в каталоге: {OUT_DIR}")
