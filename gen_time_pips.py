import subprocess
import os

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
PIPS_OUT = os.path.join(RADIO_DIR, "00_system_pips_top_hour.mp3")

# Синтезируем 5 коротких пипов (800 Гц по 100мс) с паузами по 900мс и 1 длинный (1000 Гц на 600-й секунде)
cmd = [
    "ffmpeg", "-y", "-f", "lavfi",
    "-i", "sine=frequency=800:duration=0.1",
    "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono:d=0.9",
    "-f", "lavfi", "-i", "sine=frequency=1000:duration=0.7",
    "-filter_complex",
    "[0:a][1:a][0:a][1:a][0:a][1:a][0:a][1:a][0:a][1:a][2:a]concat=n=11:v=0:a=1[out]",
    "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "128k", PIPS_OUT
]
subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"[✓] Пипы точного времени синтезированы: {PIPS_OUT}")
