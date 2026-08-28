import os
import sys
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio')
SUNO_PROFILE_URL = "https://suno.com/@7231404"

def fetch_suno_tracks():
    print(f"[🎶 SUNO IMPORTER] Скачивание вокального контента с профиля: {SUNO_PROFILE_URL}...")
    
    # Папка назначения для авторского вокального контента
    target_dir = os.path.join(BASE_DIR, 'covers')
    os.makedirs(target_dir, exist_ok=True)
    
    # Использование yt-dlp для выкачивания треков прямо из профиля Suno
    cmd = (
        f'yt-dlp --js-runtimes quickjs -x --audio-format mp3 '
        f'-o "{target_dir}/suno_%(id)s.%(ext)s" "{SUNO_PROFILE_URL}"'
    )
    
    res = os.system(cmd)
    if res == 0:
        print("[✓ SUNO IMPORTER] Все вокальные треки и спетые частушки успешно импортированы в эфир!")
    else:
        print("[!] Ошибка скачивания. Проверьте доступность профиля или обновите yt-dlp.")

if __name__ == '__main__':
    fetch_suno_tracks()
