#!/usr/bin/env python3
import os
import sys
import time
import subprocess
import requests

TMP_DIR = os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp")
MEDIA_DIR = os.path.expanduser("~/AntiVavilon/media/music")
PLAYLIST_FILE = os.path.expanduser("~/AntiVavilon/current_playlist.txt")

os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(MEDIA_DIR, exist_ok=True)

def resolve_suno_url(url):
    for marker in ["suno.com/song/", "suno.com/hook/"]:
        if marker in url:
            song_id = url.split(marker)[-1].split("?")[0].strip("/")
            direct_url = f"https://cdn1.suno.ai/{song_id}.mp3"
            print(f"[*] Распознан CDN Suno: {direct_url}")
            return direct_url
    return url

def process(source_path):
    source_path = resolve_suno_url(source_path)
    ts = int(time.time())
    tmp_raw = os.path.join(TMP_DIR, f"raw_{ts}.mp3")
    tmp_pitched = os.path.join(TMP_DIR, f"pitched_{ts}.wav")
    
    final_filename = f"track_{ts}_432hz.mp3"
    final_path = os.path.join(MEDIA_DIR, final_filename)

    if source_path.startswith("http://") or source_path.startswith("https://"):
        print(f"[*] Скачивание: {source_path}...")
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(source_path, headers=headers, stream=True, timeout=30)
        r.raise_for_status()
        with open(tmp_raw, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
    else:
        if not os.path.exists(source_path):
            print(f"[!] Файл не найден: {source_path}")
            sys.exit(1)
        tmp_raw = source_path

    print("[*] Шаг 1: Транспонирование в строй 432 Гц (asetrate=44100*432/440)...")
    subprocess.run([
        "ffmpeg", "-i", tmp_raw,
        "-af", "asetrate=44100*432/440,aresample=44100",
        "-y", tmp_pitched
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print("[*] Шаг 2: Эфирная нормализация EBU R128 (-16 LUFS)...")
    subprocess.run([
        "ffmpeg", "-i", tmp_pitched,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "libmp3lame", "-b:a", "256k",
        "-y", final_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Добавление в начало ротации активного плейлиста
    if os.path.exists(PLAYLIST_FILE):
        with open(PLAYLIST_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        new_entry = f"file '{final_path}'\n"
        with open(PLAYLIST_FILE, "w", encoding="utf-8") as f:
            f.write(new_entry + "".join(lines))
        print(f"[+] Трек успешно внедрен в плейлист: {final_path}")

    # Очистка временных файлов
    for f in [tmp_raw, tmp_pitched]:
        if os.path.exists(f) and f != source_path:
            try:
                os.remove(f)
            except OSError:
                pass

    print(f"✅ УСПЕХ: Файл готов и отправлен в эфир: {final_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 make_432_local.py <путь_к_mp3_или_url>")
        sys.exit(1)
    process(sys.argv[1])
