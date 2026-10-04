#!/usr/bin/env python3
import os
import glob
import hashlib
import subprocess
from pathlib import Path

BASE_DIR = Path("/data/data/com.termux/files/home/AntiVavilon")
MEDIA_DIR = BASE_DIR / "media"
CACHE_DIR = MEDIA_DIR / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def get_audio_duration(file_path: Path) -> float:
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", str(file_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return float(res.stdout.strip())
    except Exception:
        return 0.0

def pre_render_transition(track_a: Path, track_b: Path) -> Path:
    """
    Генерирует 3-секундный плавный переход между A и B с микро-afade (50мс)
    для устранения щелчков demuxer concat.
    """
    pair_hash = hashlib.md5(f"{track_a.name}_{track_b.name}".encode()).hexdigest()[:10]
    cached_file = CACHE_DIR / f"xf_{pair_hash}.mp3"
    temp_file = CACHE_DIR / f"xf_{pair_hash}.tmp.mp3"

    if cached_file.exists() and cached_file.stat().st_size > 10000:
        return cached_file

    dur_a = get_audio_duration(track_a)
    if dur_a < 10.0:
        return None

    # Команда пре-рендера: срез хвоста A + начало B + acrossfade
    cmd = [
        "ffmpeg", "-y", "-i", str(track_a), "-i", str(track_b),
        "-filter_complex",
        f"[0:a]atrim=start={dur_a - 3.0}:end={dur_a},asetpts=PTS-STARTPTS,afade=t=out:st=2.95:d=0.05[a0];"
        f"[1:a]atrim=start=0:end=3.0,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05[a1];"
        f"[a0][a1]acrossfade=d=2.5:c1=tri:c2=tri[out]",
        "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "128k", str(temp_file)
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40)
        if res.returncode == 0 and temp_file.exists() and temp_file.stat().st_size > 5000:
            os.replace(temp_file, cached_file)
            return cached_file
    except Exception:
        if temp_file.exists():
            try: temp_file.unlink()
            except: pass
    return None

if __name__ == "__main__":
    playlist_path = BASE_DIR / "current_playlist.txt"
    if not playlist_path.exists():
        exit(0)

    with open(playlist_path, "r", encoding="utf-8") as f:
        lines = [line.strip().replace("file '", "").replace("'", "") for line in f if line.startswith("file '")]

    count = 0
    # Пре-рендерим переходы для соседних треков в текущей сетке
    for i in range(len(lines) - 1):
        f1, f2 = Path(lines[i]), Path(lines[i+1])
        if f1.exists() and f2.exists() and f1.suffix == ".mp3" and f2.suffix == ".mp3":
            if "00_LIVE_BEACON" not in f1.name and "00_LIVE_BEACON" not in f2.name:
                res = pre_render_transition(f1, f2)
                if res:
                    count += 1
    print(f"Готово. В кэше проверено и подготовлено {count} переходов.")
