import os
import glob
import time
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
VOICES_DIR = os.path.join(BASE_DIR, 'media/radio/user_voices')
OUTPUT_DIR = os.path.join(BASE_DIR, 'media/video/ready_shorts')
BG_IMAGE = os.path.join(BASE_DIR, 'media/video/templates/bg.jpg')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BG_IMAGE), exist_ok=True)

if not os.path.exists(BG_IMAGE):
    os.system(f'ffmpeg -hide_banner -loglevel error -f lavfi -i color=c=0x1a1a2e:s=1080x1920 -vframes 1 "{BG_IMAGE}" -y')

def generate_short():
    files = sorted(glob.glob(os.path.join(VOICES_DIR, '*.mp3')), key=os.path.getmtime, reverse=True)
    if not files:
        files = glob.glob(os.path.join(BASE_DIR, 'media/radio/comedy/*.mp3'))
        if not files:
            print("[!] Нет аудиофайлов для рендера Shorts.")
            return

    audio_file = files[0]
    output_path = os.path.join(OUTPUT_DIR, f"short_{int(time.time())}.mp4")

    print(f"[🎬 RENDER] Обработка файла: {os.path.basename(audio_file)}...")
    
    cmd = (
        f'ffmpeg -hide_banner -loglevel error -loop 1 -i "{BG_IMAGE}" -i "{audio_file}" '
        f'-filter_complex "[1:a]showwaves=s=960x200:mode=line:colors=0x00fff5[v]; [0:v][v]overlay=60:1400[outv]" '
        f'-map "[outv]" -map 1:a -c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p '
        f'-c:a aac -b:a 192k -shortest "{output_path}" -y'
    )

    res = os.system(cmd)
    if res == 0 and os.path.exists(output_path):
        print(f"[✓ SHORTS] Успешный рендер: {output_path}")
        # Автоматический вызов авто-постинга
        os.system('python3 ~/AntiVavilon/publisher.py &')
    else:
        print("[!] Ошибка во время рендера видео.")

if __name__ == '__main__':
    generate_short()

# Автоматический вызов паблишера после генерации
os.system('python3 ~/AntiVavilon/shorts_publisher.py &')
