import os
import random

BASE_DIR = os.path.expanduser("~/AntiVavilon")
TALK_DIR = os.path.join(BASE_DIR, "media/radio")
MUSIC_DIR = os.path.join(BASE_DIR, "media/music")
PLAYLIST_PATH = os.path.join(TALK_DIR, "playlist.m3u")

def get_all_mp3(directory):
    mp3_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.mp3') and not file.startswith('.'):
                mp3_files.append(os.path.join(root, file))
    return mp3_files

def build_smart_playlist():
    talk_files = [f for f in get_all_mp3(TALK_DIR) if not os.path.basename(f).startswith('playlist')]
    music_files = get_all_mp3(MUSIC_DIR)
    
    if not music_files:
        print("⚠️ Музыкальные треки не найдены!")
        return

    random.shuffle(talk_files)
    random.shuffle(music_files)

    playlist = []
    talk_idx = 0

    # Правило эфирной сетки: 2 музыкальных трека -> 1 голосовой блок
    for i in range(len(music_files)):
        playlist.append(music_files[i])
        if (i + 1) % 2 == 0 and talk_idx < len(talk_files):
            playlist.append(talk_files[talk_idx])
            talk_idx += 1

    with open(PLAYLIST_PATH, "w", encoding="utf-8") as f:
        for track in playlist:
            f.write(f"{track}\n")

    print(f"📻 Сформирован радиоэфир: {len(playlist)} треков (Музыка: {len(music_files)}, Речевые: {talk_idx})")

if __name__ == '__main__':
    build_smart_playlist()
