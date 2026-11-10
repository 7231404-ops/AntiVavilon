import os
import subprocess

OUT_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline/promo")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_VIDEO = os.path.join(OUT_DIR, "radio102_promo_day.mp4")
AUDIO_IN = os.path.expanduser("~/AntiVavilon/content/jingles/time_signal.mp3")

# Исправленный фильтр без конфликтующих двоеточий
filter_complex = (
    "[1:a]showwaves=s=640x360:mode=line:colors=0x00ffcc[vwave]; "
    "[0:v][vwave]overlay=(W-w)/2:(H-h)/2:shortest=1[bg]; "
    "[bg]drawtext=text='RADIO-102 // 432 Hz':fontcolor=white:fontsize=42:x=(w-text_w)/2:y=220,"
    "drawtext=text='ANTIVAVILON':fontcolor=0x00ffcc:fontsize=36:x=(w-text_w)/2:y=280,"
    "drawtext=text='KOSTANAY - EFIR ONLINE':fontcolor=yellow:fontsize=32:x=(w-text_w)/2:y=1000,"
    "drawtext=text='@A18_SurzhikDeep_Bot':fontcolor=white:fontsize=28:x=(w-text_w)/2:y=1060[outv]"
)

cmd = [
    "nice", "-n", "15",
    "ffmpeg", "-y", "-nostats",
    "-f", "lavfi", "-i", "color=c=0x0b0e14:s=720x1280:d=15:r=30",
    "-stream_loop", "-1", "-i", AUDIO_IN,
    "-filter_complex", filter_complex,
    "-map", "[outv]", "-map", "1:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-t", "15",
    OUT_VIDEO
]

print("[*] Сборка видео-промо 432 Гц...")
res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
if res.returncode == 0:
    print(f"[✓] Промо-ролик готов: {OUT_VIDEO}")
else:
    print("[-] Ошибка FFmpeg:")
    print(res.stderr.decode(errors='ignore')[-500:])
