import os
import glob
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
MEDIA_DIR = os.path.join(BASE_DIR, 'media/radio/intros')
OUTPUT_DIR = os.path.join(BASE_DIR, 'shorts_output')
LOG_PATH = os.path.join(BASE_DIR, 'crosspost.log')

os.makedirs(OUTPUT_DIR, exist_ok=True)

def render_latest_shorts():
    # Находим самый свежий аудиомонолог
    mp3_files = glob.glob(os.path.join(MEDIA_DIR, 'talkshow_*.mp3'))
    if not mp3_files:
        print("[!] Аудиомонологи не найдены.")
        return

    latest_mp3 = max(mp3_files, key=os.path.getmtime)
    filename = os.path.basename(latest_mp3).replace('.mp3', '.mp4')
    output_mp4 = os.path.join(OUTPUT_DIR, filename)

    if os.path.exists(output_mp4):
        print("[!] Свежее видео уже отрендерено.")
        return

    # Достаем последний текст из crosspost.log
    text_overlay = "AntiVavilon FM | Территория Смыслов"
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, 'r', encoding='utf-8') as f:
            lines = [l.strip() for l in f if l.strip()]
            if lines:
                last_line = lines[-1]
                if ": " in last_line:
                    text_overlay = last_line.split(": ", 1)[1][:80] + "..."

    # Рендеринг вертикального Shorts 1080x1920 через FFmpeg
    # Генерируем аудиовизуализацию showwaves (осциллограмму) на темном фоне
    cmd = (
        f'ffmpeg -y -i "{latest_mp3}" -filter_complex "'
        f'color=c=black:s=1080x1920:d=60[bg];'
        f'[0:a]showwaves=s=1080x400:mode=line:colors=0x00FFCC[waves];'
        f'[bg][waves]overlay=(W-w)/2:(H-h)/2[v1];'
        f'[v1]drawtext=text=\'{text_overlay}\':fontcolor=white:fontsize=40:x=(w-text_w)/2:y=H-400:fix_bounds=true[v]" '
        f'-map "[v]" -map 0:a -c:v libx264 -preset ultrafast -threads 2 -c:a copy -shortest "{output_mp4}"'
    )

    print(f"[*] Старт рендеринга Shorts для: {os.path.basename(latest_mp3)}")
    res = os.system(cmd + " > /dev/null 2>&1")
    
    if res == 0:
        print(f"[✓ SHORTS RENDERED] Готовый ролик: {output_mp4}")
    else:
        print("[!] Ошибка рендеринга FFmpeg.")

if __name__ == '__main__':
    render_latest_shorts()
