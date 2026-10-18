#!/usr/bin/env python3
import asyncio
import os
import sys
import json
import hashlib
import subprocess
from pathlib import Path
import edge_tts

TMP_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/tmp/tts_003')
TMP_DIR.mkdir(parents=True, exist_ok=True)
MASTER_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay/audio/master')
STORIES_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay/db/stories')

lines = [
    # 1. Дискриминант
    ("ru-RU-SvetlanaNeural", "+15Hz", "+10%", "80", "160",
     "Внимание перекрёстку Баймагамбетова и Тарана! Бэ квадрат минус четыре а цэ строго больше нуля! Траектории движения не могут сливаться! Поток обязан разделиться ровно на два действительных различных корня: один уходит на мост через Тобол, второй — на вокзал! Кто посмел занизить коэффициент а?!",
     "part_1.mp3"),

    # 2. Ноль
    ("ru-RU-DmitryNeural", "-20Hz", "-15%", "20", "110",
     "Дискриминант... умерь свои колебания. Я — центральный репер. Я обнуляю свободный член уравнения цэ. Исходная точка неподвижна. Все твои мнимые и действительные траектории сходятся в моем начале координат. Здесь нет разделения. Здесь покой.",
     "part_2.mp3"),

    # 3. Таз
    ("ru-RU-DmitryNeural", "-5Hz", "+0%", "45", "140",
     "Таз уполномочен зафиксировать предельный резонанс! Когда Дискриминант спорит с Нолем на перекрёстке, на моем оцинкованном дне дрожит дождевая вода! Асфальт колеблется с частотой пятьдесят герц! Если дискриминант станет отрицательным, мы провалимся в комплексную плоскость прямо возле центрального сквера!",
     "part_3.mp3"),

    # 4. Дискриминант
    ("ru-RU-SvetlanaNeural", "+15Hz", "+10%", "80", "160",
     "Никакой комплексной плоскости! Светофорный контроллер держит баланс! Парабола касается оси икс ровно в одной точке: минус бэ деленное на два а! Корень один, вещественный, кратности два!",
     "part_4.mp3"),

    # 5. Ноль
    ("ru-RU-DmitryNeural", "-20Hz", "-15%", "20", "110",
     "Вот и договорились. Ноль плюс ноль равен единице в масштабе вечности. Перекрёсток свободен. Продолжаем движение.",
     "part_5.mp3")
]

async def synthesize_edge(voice, pitch, rate, text, out_file, retries=2):
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(text, voice, pitch=pitch, rate=rate)
            await communicate.save(str(out_file))
            return True
        except Exception:
            await asyncio.sleep(attempt * 2)
    return False

def synthesize_espeak(pitch, speed, text, out_file):
    wav_path = str(out_file).replace('.mp3', '.wav')
    subprocess.run([
        "espeak", "-v", "ru",
        "-p", str(pitch),
        "-s", str(speed),
        "-w", wav_path,
        text
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", wav_path,
        "-c:a", "libmp3lame", "-b:a", "128k",
        str(out_file)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    if os.path.exists(wav_path):
        os.remove(wav_path)

async def main():
    print("[1/3] Синтез аудиоспектакля kst-lore-000003...")
    concat_list = []

    for i, (voice, pitch, rate, esp_pitch, esp_speed, text, fname) in enumerate(lines):
        out_file = TMP_DIR / fname
        if out_file.exists() and out_file.stat().st_size > 1000:
            print(f"  * Реплика {i+1} из кэша: {fname}")
            concat_list.append(f"file '{out_file}'")
            continue

        print(f"  + Реплика {i+1}...")
        ok = await synthesize_edge(voice, pitch, rate, text, out_file)
        if not ok:
            print(f"  [!] Edge-TTS недоступен. Сработал espeak для {fname}")
            synthesize_espeak(esp_pitch, esp_speed, text, out_file)

        concat_list.append(f"file '{out_file}'")
        await asyncio.sleep(1.0)

    list_file = TMP_DIR / "concat_list.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_list) + "\n")

    out_master = MASTER_DIR / "kst-lore-000003.mp3"
    print(f"[2/3] Склейка и нормализация: {out_master.name}...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-filter:a", "volume=1.2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        str(out_master)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print("[3/3] Расчет SHA-256 и регистрация карточки...")
    with open(out_master, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()

    res_dur = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_master)
    ], capture_output=True, text=True)
    duration = round(float(res_dur.stdout.strip() or 0.0), 1)

    json_path = STORIES_DIR / "kst-lore-000003.json"
    with open(json_path, "r", encoding="utf-8") as f:
        card = json.load(f)

    card["audio"]["master_sha256"] = h
    card["audio"]["duration_sec"] = duration
    card["lifecycle"]["status"] = "approved"
    card["lifecycle"]["queued_at"] = None

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(card, f, ensure_ascii=False, indent=2)

    print(f"[OK] Спектакль kst-lore-000003 готов! Хронометраж: {duration}с. SHA-256: {h}")

if __name__ == "__main__":
    asyncio.run(main())
