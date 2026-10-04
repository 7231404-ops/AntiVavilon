#!/usr/bin/env python3
import os
import glob
import random

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
MEDIA_DIR = os.path.join(BASE_DIR, "media")
BEACON = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_CURRENT.mp3")
PLAYLIST_FILE = os.path.join(BASE_DIR, "current_playlist.txt")

# Ищем все композиции больше 1.5 МБ
music_files = []
search_dirs = [
    os.path.join(MEDIA_DIR, "music", "**", "*.mp3"),
    os.path.join(MEDIA_DIR, "playlist", "*.mp3"),
    os.path.join(BASE_DIR, "custom_radio", "tracks", "*.mp3"),
    os.path.join(MEDIA_DIR, "radio", "music", "**", "*.mp3")
]

for p in search_dirs:
    for f in glob.glob(p, recursive=True):
        if os.path.isfile(f) and os.path.getsize(f) > 1500000:
            music_files.append(f)

music_files = list(set(music_files))
random.shuffle(music_files)

# Короткие джинглы станции
jingles = [f for f in glob.glob(os.path.join(MEDIA_DIR, "jingles", "**", "*.mp3"), recursive=True)
           if os.path.getsize(f) < 200000]

# Формируем структуру: 1 маяк (время/погода) -> 5-6 треков -> короткий джингл
playlist_lines = []
for idx, track in enumerate(music_files):
    if idx % 6 == 0:
        playlist_lines.append(f"file '{BEACON}'")
    playlist_lines.append(f"file '{track}'")
    if idx % 3 == 0 and jingles:
        playlist_lines.append(f"file '{random.choice(jingles)}'")

with open(PLAYLIST_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(playlist_lines) + "\n")

print(f"Готово! В сетку вошло {len(music_files)} крупных треков и песен. Маяк звучит каждые 6 композиций.")
