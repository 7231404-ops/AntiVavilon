#!/usr/bin/env python3
import os
import glob
import random

BASE_DIR = os.path.expanduser("~/AntiVavilon")
MUSIC_DIR = os.path.join(BASE_DIR, "media/music")
PLAYLIST_DIR = os.path.join(BASE_DIR, "media/playlist")
OUT_PLAYLIST = os.path.join(BASE_DIR, "night_playlist.txt")

def collect_tracks():
    tracks = []
    # 1. Приоритет: готовые треки 432 Гц
    for pattern in ["*432hz*.mp3", "*night*.mp3", "*ambient*.mp3"]:
        tracks.extend(glob.glob(os.path.join(MUSIC_DIR, pattern)))
        tracks.extend(glob.glob(os.path.join(PLAYLIST_DIR, pattern)))
    
    # 2. Если треков 432 Гц мало, добираем общую медиатеку
    if len(tracks) < 5:
        all_mp3 = glob.glob(os.path.join(MUSIC_DIR, "*.mp3")) + glob.glob(os.path.join(PLAYLIST_DIR, "*.mp3"))
        tracks.extend([t for t in all_mp3 if t not in tracks])

    tracks = list(dict.fromkeys(tracks)) # дедупликация
    random.shuffle(tracks)
    return tracks

def build():
    tracks = collect_tracks()
    if not tracks:
        print("[!] Ошибка: медиафайлы не найдены.")
        return

    with open(OUT_PLAYLIST, "w", encoding="utf-8") as f:
        for t in tracks:
            f.write(f"file '{t}'\n")

    print(f"✅ Ночной плейлист 432 Гц сформирован ({len(tracks)} треков): {OUT_PLAYLIST}")

if __name__ == "__main__":
    build()
