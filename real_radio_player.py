import os, subprocess, time, sys

BASE_DIR = os.path.expanduser('~/AntiVavilon')
PLAYLIST_FILE = os.path.join(BASE_DIR, 'data', 'smart_playlist.txt')

def main():
    if not os.path.exists(PLAYLIST_FILE):
        sys.exit(1)

    # Убиваем любые старые mpv перед чистым запуском
    subprocess.run(["pkill", "-9", "-x", "mpv"], stderr=subprocess.DEVNULL)
    time.sleep(1)

    # Запускаем MPV напрямую в режиме бесконечного перемешанного плейлиста
    # Потребляет минимум ОЗУ и не зависит от IPC-сокетов
    cmd = [
        "mpv",
        "--no-video",
        "--really-quiet",
        "--shuffle",
        f"--playlist={PLAYLIST_FILE}"
    ]
    
    subprocess.run(cmd)

if __name__ == "__main__":
    main()
