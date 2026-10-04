import subprocess
from pathlib import Path

SD_OUT = Path("/sdcard/Download")
out_mp3 = SD_OUT / "Test_Ambient_432Hz.mp3"
duration = 10

# Комплексный граф фильтров звука:
# 1. Синус 432 Гц (громкость 0.08)
# 2. Суб-бас 108 Гц (громкость 0.12)
# 3. Розовый шум через обрезку низких частот (громкость 0.04)
# 4. Плавная атака (fade-in 1.5s) и затухание (fade-out 1.5s)
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", f"sine=frequency=432:duration={duration}",
    "-f", "lavfi", "-i", f"sine=frequency=108:duration={duration}",
    "-f", "lavfi", "-i", f"anoisesrc=color=pink:sample_rate=44100:duration={duration}",
    "-filter_complex",
    f"[0:a]volume=0.08[t432];"
    f"[1:a]volume=0.12[t108];"
    f"[2:a]lowpass=f=280,volume=0.05[noise];"
    f"[t432][t108][noise]amix=inputs=3:dropout_transition=0,afade=t=in:ss=0:d=1.5,afade=t=out:st={duration-1.5}:d=1.5[out]",
    "-map", "[out]",
    "-c:a", "libmp3lame", "-b:a", "192k",
    str(out_mp3)
]

print("[*] Генерация кинематографичного дрона 432 Гц...")
subprocess.run(cmd, check=True)
print(f"[✓] Готово! Прослушайте файл в плеере или проводнике:\n    {out_mp3}")
