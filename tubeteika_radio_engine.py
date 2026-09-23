#!/data/data/com.termux/files/usr/bin/python3
import sqlite3, subprocess, time, random
from pathlib import Path
from datetime import datetime

BASE = Path.home() / "AntiVavilon"
DB = BASE / "radio.db"
RUN = BASE / "run"
LOG_DIR = BASE / "logs"
LOG = LOG_DIR / "radio_engine.log"
RUN.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line+"\n")
    try:
        conn = sqlite3.connect(DB)
        conn.execute("INSERT INTO live_logs(event, timestamp) VALUES (?,?)", (msg, ts))
        conn.commit()
        conn.close()
    except: pass

def get_duration(path, db_dur=None):
    if db_dur and db_dur > 0:
        return float(db_dur)
    try:
        cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)]
        out = subprocess.check_output(cmd, text=True).strip()
        return float(out)
    except:
        return 40.0

def get_daypart():
    h = datetime.now().hour
    if 6 <= h < 10: return "Morning Drive"
    if 10 <= h < 16: return "Workday Focus"
    if 16 <= h < 20: return "Evening Drive"
    if 20 <= h < 23: return "Lounge Prime"
    return "Night Shift"

def get_tracks():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    rows = cur.execute("SELECT file_path, track_title, duration_sec FROM playlist_tracks").fetchall()
    conn.close()
    real = []
    for fp, title, dur in rows:
        p = Path(fp)
        if p.exists():
            real.append((p, title, dur))
        else:
            # пробуем имя файла в BASE
            alt = BASE / Path(fp).name
            if alt.exists():
                real.append((alt, title, dur))
            else:
                log(f"MISSING FILE: {fp}")
    return real

def play_file(path):
    subprocess.run(["pkill", "-f", "termux-media-player"], stderr=subprocess.DEVNULL)
    time.sleep(0.6)
    cmd = ["termux-media-player", "play", str(path)]
    log(f"PLAY > {path.name}")
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    log("=== RADIO-102 Тюбитейка ENGINE START ===")
    log(f"Daypart: {get_daypart()}")
    tracks = get_tracks()
    if not tracks:
        log("FATAL: 0 треков на диске")
        exit(1)
    log(f"Loaded {len(tracks)} assets: {[t[1] for t in tracks]}")

    while True:
        log(f"--- CLOCK: {get_daypart()} ---")
        random.shuffle(tracks)
        for path, title, db_dur in tracks:
            dur = get_duration(path, db_dur)
            play_file(path)
            log(f"NOW: {title} | {dur:.1f}s | {path.name}")
            time.sleep(max(1, dur - 0.8))
