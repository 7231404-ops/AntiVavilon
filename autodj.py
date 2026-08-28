#!/usr/bin/env python3
import time
import subprocess
import os
import random

BASE_DIR = os.path.expanduser("~/AntiVavilon/station_content")
PLAYLIST_PATH = os.path.expanduser("~/AntiVavilon/playlist.m3u")
LANGS = ["ru", "kk", "en"]

def stop_mpv():
    subprocess.run("pkill -f mpv", shell=True, stderr=subprocess.DEVNULL)

def play_multilang_jingle():
    lang = random.choice(LANGS)
    jingle_path = os.path.join(BASE_DIR, lang, "jingles", "intro.mp3")
    if os.path.exists(jingle_path):
        subprocess.run(f"mpv --no-video '{jingle_path}'", shell=True)

def play_time_announcement():
    subprocess.run("python3 ~/AntiVavilon/gen_dynamic_info.py", shell=True)
    time_file = os.path.join(BASE_DIR, "ru", "jingles", "time_now.mp3")
    if os.path.exists(time_file):
        subprocess.run(f"mpv --no-video '{time_file}'", shell=True)

def main():
    print("📻 [Радио Тюбетейка - M3U Engine] Эфирный комплекс запущен!")
    track_counter = 0

    while True:
        if not os.path.exists(PLAYLIST_PATH) or os.path.getsize(PLAYLIST_PATH) == 0:
            print("⚠️ Плейлист пуст. Пересоздаем...")
            subprocess.run("~/AntiVavilon/make_playlist.sh", shell=True)
            time.sleep(5)
            continue

        with open(PLAYLIST_PATH, "r", encoding="utf-8") as f:
            tracks = [line.strip() for line in f if line.strip()]

        for track in tracks:
            if not os.path.exists(track):
                continue

            # Каждые 3 трека — джингл
            if track_counter > 0 and track_counter % 3 == 0:
                play_multilang_jingle()

            # Каждые 7 треков — точное время
            if track_counter > 0 and track_counter % 7 == 0:
                play_time_announcement()

            track_name = os.path.basename(track)
            print(f"🎶 [ЭФИР #{track_counter + 1}] Играет: {track_name}")
            
            # Играем строго один файл за раз
            subprocess.run(f"mpv --no-video '{track}'", shell=True)
            track_counter += 1

        print("🔄 Полный круг проигран! Перемешиваем плейлист...")
        subprocess.run("~/AntiVavilon/make_playlist.sh", shell=True)

if __name__ == "__main__":
    main()
