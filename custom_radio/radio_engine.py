import os
import sys
import glob
import subprocess
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRACKS_DIR = os.path.join(BASE_DIR, "tracks")
JINGLES_DIR = os.path.join(BASE_DIR, "jingles")
PLAYLIST_FILE = os.path.join(BASE_DIR, "stream", "playlist.txt")

def generate_playlist():
    """Сборка динамического плейлиста из папок треков и джинглов."""
    tracks = glob.glob(f"{TRACKS_DIR}/*.mp3") + glob.glob(f"{TRACKS_DIR}/*.wav")
    jingles = glob.glob(f"{JINGLES_DIR}/*.mp3") + glob.glob(f"{JINGLES_DIR}/*.wav")
    
    if not tracks:
        print("[WARN] Папка custom_radio/tracks пуста! Добавьте MP3-файлы.")
        return False
        
    lines = []
    for i, track in enumerate(tracks):
        lines.append(f"file '{track}'")
        # Вставляем джингл каждые 3 трека
        if jingles and (i + 1) % 3 == 0:
            jingle = jingles[i % len(jingles)]
            lines.append(f"file '{jingle}'")
            
    with open(PLAYLIST_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
        
    print(f"[OK] Плейлист обновлен: {len(lines)} элементов в ротации.")
    return True

def run_broadcast():
    """Запуск FFmpeg вещателя с компрессией и фильтрацией 432 Гц."""
    if not generate_playlist():
        return

    cmd = [
        "ffmpeg",
        "-re",
        "-f", "concat",
        "-safe", "0",
        "-i", PLAYLIST_FILE,
        "-af", "highpass=f=30, lowpass=f=15000, volume=0.85",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        "-ar", "44100",
        "-f", "mpegts",
        "pipe:1"
    ]

    print("[SYSTEM] Custom Radio Station Online | Standalone Engine Active")
    process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    process.wait()

if __name__ == "__main__":
    run_broadcast()
