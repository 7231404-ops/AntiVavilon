#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import sqlite3
import subprocess
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "radio.db"
LOG_FILE = BASE_DIR / "var" / "log" / "radio_engine.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    print(line, end="")

def get_track_list():
    tracks = []
    if not DB_PATH.exists():
        log(f"[ERROR] База {DB_PATH} не найдена!")
        return tracks

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # 1. Забираем треки из таблицы playlist_tracks
        cur.execute("SELECT file_path, track_title FROM playlist_tracks")
        for r in cur.fetchall():
            if r[0] and Path(r[0]).exists():
                tracks.append((r[0], r[1]))
        
        # 2. Забираем контент из content_assets
        cur.execute("SELECT audio_path, title FROM content_assets WHERE is_active=1")
        for r in cur.fetchall():
            if r[0] and Path(r[0]).exists():
                tracks.append((r[0], r[1]))

        conn.close()
    except Exception as e:
        log(f"[ERROR] Чтение БД: {e}")

    # Fallback: автопоиск mp3-файлов, если в таблицах ссылки устарели
    if not tracks:
        for p in BASE_DIR.glob("*.mp3"):
            tracks.append((str(p), p.stem))
        for p in (BASE_DIR / "outputs").glob("*.mp3"):
            tracks.append((str(p), p.stem))

    return tracks

def record_live_log(track_title):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("INSERT INTO live_logs (event_type, message, created_at) VALUES (?, ?, ?)",
                    ("BROADCAST", f"Playing: {track_title}", now))
        conn.commit()
        conn.close()
    except Exception:
        pass

def main():
    log("=== ЗАПУСК РАДИОВЕЩАТЕЛЬНОГО ДВИЖКА TCH-20 ===")
    
    while True:
        tracks = get_track_list()
        if not tracks:
            log("[WARN] Нет доступных аудиофайлов для вещания. Ожидание 15 секунд...")
            time.sleep(15)
            continue

        log(f"[+] Найдено треков в реестре: {len(tracks)}")
        
        for path, title in tracks:
            log(f"🎙 В ЭФИРЕ: {title} ({path})")
            record_live_log(title)
            
            # Проигрывание с выравниванием потока через ffmpeg
            cmd = ["ffmpeg", "-re", "-i", path, "-f", "null", "-"]
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            except Exception as e:
                log(f"[!] Ошибка воспроизведения {title}: {e}")
                time.sleep(1)

if __name__ == "__main__":
    main()
