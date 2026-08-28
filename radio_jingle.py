import os, subprocess, time

BASE_DIR = os.path.expanduser('~/AntiVavilon')
JINGLE_FILE = os.path.join(BASE_DIR, 'data', 'jingle.wav')

def generate_and_play_jingle():
    current_time = time.strftime("%H:%M")
    text = f"В эфире радио А 18. Точное время {current_time}"
    
    # Генерация голоса через espeak
    subprocess.run(["espeak-ng", "-v", "ru", "-w", JINGLE_FILE, text], stderr=subprocess.DEVNULL)
    
    # Вставка в текущий MPV поток
    if os.path.exists(JINGLE_FILE):
        subprocess.run(["mpv", "--no-video", "--really-quiet", JINGLE_FILE], stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    generate_and_play_jingle()
