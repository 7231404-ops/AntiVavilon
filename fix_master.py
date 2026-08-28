import subprocess
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
OUTPUTS_DIR = BASE_DIR / "outputs"
AUDIO_DIR = BASE_DIR / "audio_tracks"

# Проверяем наличие всех 7 кадров
scenes = ["scene_01.png", "scene_02.png", "scene_03.png", "scene_04.png", "scene_05.png", "scene_06.png", "final.png"]
for s in scenes:
    if not (OUTPUTS_DIR / s).exists():
        print(f"[!] Файл {s} не найден в outputs/")

print("[*] Сборка кристально чистого видео с плавными склейками (Crossfade)...")

# 7 сцен по 4 секунды с нахлёстом crossfade в 0.5 секунды
# Итоговая длительность: 7 * 4 - 6 * 0.5 = 25 секунд
input_args = []
for s in scenes:
    input_args.extend(["-loop", "1", "-t", "4", "-i", str(OUTPUTS_DIR / s)])

filter_complex = (
    "[0:v]scale=1280:720,setsar=1,fps=25[v0];"
    "[1:v]scale=1280:720,setsar=1,fps=25[v1];"
    "[2:v]scale=1280:720,setsar=1,fps=25[v2];"
    "[3:v]scale=1280:720,setsar=1,fps=25[v3];"
    "[4:v]scale=1280:720,setsar=1,fps=25[v4];"
    "[5:v]scale=1280:720,setsar=1,fps=25[v5];"
    "[6:v]scale=1280:720,setsar=1,fps=25[v6];"
    "[v0][v1]xfade=transition=fade:duration=0.5:offset=3.5[x1];"
    "[x1][v2]xfade=transition=fade:duration=0.5:offset=7.0[x2];"
    "[x2][v3]xfade=transition=fade:duration=0.5:offset=10.5[x3];"
    "[x3][v4]xfade=transition=fade:duration=0.5:offset=14.0[x4];"
    "[x4][v5]xfade=transition=fade:duration=0.5:offset=17.5[x5];"
    "[x5][v6]xfade=transition=fade:duration=0.5:offset=21.0[v_final];"
    "anoisesrc=d=25:c=pink:r=44100:a=0.06,bandpass=f=600:width_type=h:w=350[wind];"
    "sine=f=110:d=25,volume=0.15[bass];"
    "[wind][bass]amix=inputs=2[ambient];"
    "[7:a]volume=2.2,apad=whole_dur=25[speech];"
    "[ambient][speech]amix=inputs=2:duration=first,afade=t=in:ss=0:d=1,afade=t=out:st=23:d=2,aformat=channel_layouts=stereo[a_final]"
)

v_merged = AUDIO_DIR / "v_merged.mp3"
final_output = OUTPUTS_DIR / "AntiVavilon_PERFECT.mp4"

cmd = [
    "ffmpeg", "-y",
    *input_args,
    "-i", str(v_merged),
    "-filter_complex", filter_complex,
    "-map", "[v_final]",
    "-map", "[a_final]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "main",
    "-c:a", "aac", "-b:a", "192k",
    "-t", "25",
    str(final_output)
]

res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"\n[OK] ФИЛЬМ УСПЕШНО СОБРАН: {final_output}")
    os.system(f"cp {final_output} /sdcard/Download/ 2>/dev/null || true")
    print("[+] Файл экспортирован в /sdcard/Download/AntiVavilon_PERFECT.mp4")
else:
    print(f"[!] Ошибка ffmpeg: {res.stderr}")
