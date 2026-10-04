#!/usr/bin/env python3
import os
import sys
import json
import re
import hashlib
import subprocess
from pathlib import Path

BASE_DIR = Path("/data/data/com.termux/files/home/AntiVavilon")
INCOMING_DIR = BASE_DIR / "media" / "incoming"
INCOMING_DIR.mkdir(parents=True, exist_ok=True)

TARGET_LOUDNORM = "I=-16:TP=-1.5:LRA=11"

def is_valid_audio(path: Path) -> bool:
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=5
        )
        return r.returncode == 0 and float(r.stdout.strip() or 0) > 0.2
    except Exception:
        return False

def process_audio_file(src_path: Path, prefix: str = "request") -> Path:
    if not src_path.is_file():
        raise FileNotFoundError(f"Файл {src_path} не найден.")

    if src_path.stat().st_size < 8192:
        raise ValueError(f"Файл слишком короткий или пустой: {src_path.name}")

    if not is_valid_audio(src_path):
        raise ValueError(f"Файл {src_path.name} поврежден или короче 0.2 сек.")

    # 1. Первый проход: сканирование EBU R128
    scan_cmd = [
        "ffmpeg", "-hide_banner", "-i", str(src_path),
        "-af", f"loudnorm={TARGET_LOUDNORM}:print_format=json",
        "-f", "null", "-"
    ]
    res = subprocess.run(scan_cmd, capture_output=True, text=True)
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', res.stderr, re.DOTALL)
    if not m:
        raise RuntimeError(f"Сбой замера loudnorm:\n{res.stderr[-300:]}")

    data = json.loads(m.group(0))

    filt = (
        f"loudnorm={TARGET_LOUDNORM}:"
        f"measured_I={data['input_i']}:"
        f"measured_TP={data['input_tp']}:"
        f"measured_LRA={data['input_lra']}:"
        f"measured_thresh={data['input_thresh']}:"
        f"offset={data.get('target_offset', 0)}:"
        f"linear=true"
    )

    file_hash = hashlib.md5(src_path.name.encode()).hexdigest()[:8]
    tmp_path = INCOMING_DIR / f"{prefix}_{file_hash}.part"
    dst_path = INCOMING_DIR / f"{prefix}_{file_hash}.mp3"

    # 2. Второй проход: нормализация + явный формат -f mp3
    convert_cmd = [
        "ffmpeg", "-y", "-i", str(src_path),
        "-af", filt,
        "-ar", "44100", "-ac", "2", "-b:a", "128k",
        "-write_xing", "0",
        "-write_id3v2", "0",
        "-f", "mp3",
        str(tmp_path)
    ]
    r = subprocess.run(convert_cmd, capture_output=True, text=True)
    if r.returncode != 0:
        if tmp_path.exists():
            tmp_path.unlink()
        raise RuntimeError(f"FFmpeg render error (code {r.returncode}):\n{r.stderr[-300:]}")

    if not is_valid_audio(tmp_path):
        if tmp_path.exists():
            tmp_path.unlink()
        raise RuntimeError("Сгенерированный MP3 не прошел валидацию ffprobe.")

    os.replace(tmp_path, dst_path)
    print(f"[OK] Готово к эфиру: {dst_path.name}")
    return dst_path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 tubeteika_requests.py <файл> [voice/song]")
        sys.exit(1)
    process_audio_file(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "request")
