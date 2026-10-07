#!/usr/bin/env python3
import sys
import os
import subprocess
import time

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")

CHIME_FILE = os.path.join(AUDIO_DIR, "station_chime.wav")
OUTRO_FILE = os.path.join(AUDIO_DIR, "station_outro.wav")
STREAM_FILE = os.path.join(AUDIO_DIR, "station_song.mp3")

def play_jingle(text=None):
    if os.path.exists(CHIME_FILE):
        subprocess.run(["termux-media-player", "play", CHIME_FILE])
        time.sleep(2.0)
    if text:
        subprocess.run(["termux-tts-speak", "-l", "ru", "-p", "1.0", "-r", "0.92", text])

def play_outro():
    if os.path.exists(OUTRO_FILE):
        subprocess.run(["termux-media-player", "play", OUTRO_FILE])

def play_stream():
    if os.path.exists(STREAM_FILE):
        subprocess.run(["termux-media-player", "play", STREAM_FILE])
    else:
        print("[-] Файл station_song.mp3 не найден.")

def stop_sound():
    subprocess.run(["termux-media-player", "stop"])

def main():
    if len(sys.argv) < 2:
        print("Использование: station_sound.py [jingle|outro|stream|stop] [сообщение]")
        return
    cmd = sys.argv[1].lower()
    if cmd == "jingle":
        msg = sys.argv[2] if len(sys.argv) > 2 else "Внимание! Станция Костанай. Путь один свободен."
        play_jingle(msg)
    elif cmd == "outro":
        play_outro()
    elif cmd == "stream":
        play_stream()
    elif cmd == "stop":
        stop_sound()
    else:
        print(f"[-] Неизвестная команда: {cmd}")

if __name__ == "__main__":
    main()
