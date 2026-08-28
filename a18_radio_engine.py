import os
import sys
import time
import random
import subprocess
from datetime import datetime

MUSIC_DIR = os.path.expanduser('~/AntiVavilon/music')
LOG_FILE = os.path.expanduser('~/AntiVavilon/radio_engine.log')

os.makedirs(MUSIC_DIR, exist_ok=True)

def log(text):
    msg = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}"
    print(msg)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(msg + '\n')
    except Exception:
        pass

def play_file(filepath):
    cmd = ["mpv", "--no-video", "--really-quiet", filepath]
    try:
        proc = subprocess.Popen(cmd)
        proc.wait(timeout=300)
    except subprocess.TimeoutExpired:
        proc.kill()
        log(f"⚠️ TIMEOUT: Файл снят по таймауту: {os.path.basename(filepath)}")
    except Exception as e:
        log(f"❌ ERROR: Ошибка воспроизведения: {e}")

def main():
    log("🚀 ENGINE 4.0: Радиостанция AntiVavilon запечатана!")
    last_played = None

    while True:
        try:
            files = [os.path.join(MUSIC_DIR, f) for f in os.listdir(MUSIC_DIR) if f.endswith('.mp3')]
            if not files:
                log("⚠️ WARNING: Папка музыки пуста. Ожидание 10 секунд...")
                time.sleep(10)
                continue

            choice = random.choice(files)
            if len(files) > 1 and choice == last_played:
                continue

            last_played = choice
            track_name = os.path.basename(choice)
            log(f"🎶 NOW PLAYING: {track_name}")
            
            play_file(choice)
            time.sleep(1)

        except Exception as e:
            log(f"💥 CRITICAL: Сбой в цикле: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()
