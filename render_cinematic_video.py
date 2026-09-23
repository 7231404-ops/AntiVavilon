import os
import subprocess
import glob

VIDEO_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/videos")
AUDIO_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/audio")
OUT_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/videos_hd")
os.makedirs(OUT_DIR, exist_ok=True)

# Ищем первый трек для тестового кинематографичного рендера
audio_files = glob.glob(os.path.join(AUDIO_DIR, "*.mp3"))
if not audio_files:
    print("❌ Аудиофайлы не найдены в", AUDIO_DIR)
    exit(1)

input_audio = audio_files[0]
base_name = os.path.basename(input_audio).replace(".mp3", "")
output_video = os.path.join(OUT_DIR, f"{base_name}_cinematic.mp4")

print(f"🎬 Рендерим кинематографичный ролик для: {base_name}...")

# FFmpeg фильтр:
# 1. Процедурный живой техногенный градиент на фоне (1080x1920)
# 2. Неоновый динамический спектрограф (showwaves / avectorscope / showspectrumpic)
# 3. Киберпанк оверлей и текстовый блок A18 Core
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30",  # Базовый видеопоток
    "-i", input_audio,                                        # Аудиодорожка
    "-filter_complex",
    "[0:v]eq=brightness=-0.3:contrast=1.4:saturation=1.8,boxblur=10:5[bg];"  # Эффект глубокого неонового блюра
    "[1:a]showwaves=s=960x320:mode=p2p:colors=0x00ffcc|0x0077ff:scale=cbrt[wave];"  # Неоновая волна
    "[bg][wave]overlay=(W-w)/2:H/2+200[v1];"  # Наложение волны
    "[v1]drawtext=text='A18 CORE // ANTI-BABYLON':fontcolor=0x00ffff:fontsize=48:x=(w-text_w)/2:y=280:"
    "box=1:boxcolor=0x000000@0.7:boxborderw=15,"
    "drawtext=text='SYSTEM BROADCAST 2026':fontcolor=0xffffff:fontsize=32:x=(w-text_w)/2:y=360:"
    "box=1:boxcolor=0x000000@0.5:boxborderw=10,"
    "drawtext=text='Кликните ссылку в профиле для доступа к ядру':fontcolor=0xffcc00:fontsize=36:x=(w-text_w)/2:y=H-320:"
    "box=1:boxcolor=0x000000@0.8:boxborderw=12[outv]",
    "-map", "[outv]",
    "-map", "1:a",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    output_video
]

subprocess.run(cmd, check=True)
print(f"✅ Готово! Файл сохранен в: {output_video}")
