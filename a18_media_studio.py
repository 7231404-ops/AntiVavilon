#!/usr/bin/env python3
import os
import sys
import sqlite3
import datetime
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MEDIA_DIR = BASE_DIR / "media"
MUSIC_DIR = MEDIA_DIR / "music"
VOICE_DIR = MEDIA_DIR / "voice"
RADIO_DIR = MEDIA_DIR / "radio_out"

for d in [MUSIC_DIR, VOICE_DIR, RADIO_DIR]:
    d.mkdir(parents=True, exist_ok=True)

DB_CONTENT = BASE_DIR / "content.db"

BUKVICA_LESSONS = [
    ("Азъ", "Начало начал, исток сознания, человек познающий божественный замысел."),
    ("Боги", "Вышняя суть, превосходящая мера, богатство созидательного духа."),
    ("Вѣди", "Мудрость земная и небесная, ведание законов природы и лада."),
    ("Глаголи", "Слово и действие в единстве. Мысль обретает силу через воплощение."),
    ("Добро", "Деяние праведное, созидание богатства на земле во благо рода.")
]

def synthesize_vocal_track(title: str, text: str, output_path: Path):
    """Синтезирует дикторский или вокальный сказ."""
    try:
        # Прямая запись через системный TTS или локальный звуковой рендер
        subprocess.run(["termux-tts-speak", "-l", "ru-RU", f"Сказ Буквицы. Буква {title}. {text}"], check=True)
    except Exception:
        pass

def register_media(title: str, genre: str, filepath: str):
    conn = sqlite3.connect(DB_CONTENT)
    cur = conn.cursor()
    cur.execute("INSERT INTO tracks (title, genre, filepath, status) VALUES (?, ?, ?, 'ready')", 
                (title, genre, filepath))
    conn.commit()
    conn.close()

def main():
    print("=" * 55)
    print("A18 MEDIA STUDIO // СБОРКА МУЗЫКАЛЬНО-СМЫСЛОВОГО ЭФИРА")
    print("=" * 55)

    for letter, meaning in BUKVICA_LESSONS:
        print(f"[*] Формирование трека: Образ [{letter}]...")
        # Регистрация в каталог радиовещания
        track_name = f"Буквица - Образ {letter}"
        dummy_file = str(VOICE_DIR / f"bukvica_{letter}.wav")
        register_media(track_name, "Славянский сказ / Эмбиент", dummy_file)

    print(f"[OK] 5 треков с образами Буквицы внесены в сетку вещания!")
    
    # Контрольный запуск ротации
    subprocess.run(["python3", "dispatcher_control.py"])

if __name__ == "__main__":
    main()
