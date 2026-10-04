#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import time
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media"
TRACKS_DIR = MEDIA_DIR / "tracks"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
TRACKS_DIR.mkdir(parents=True, exist_ok=True)

VOICE_TEXT = (
    "Говорит узел ТЧ двадцать. Костанай. Пространство Антивавилона. "
    "Здесь собирается мера, слово и дело. Ноль плюс ноль рождает единицу действия. "
    "Мы убираем внешний шум и возвращаем гармонию резонанса четырехсот тридцати двух герц. "
    "Своя земля, свое железо, своя автономия. Эфир чист. Радио сто два на волне."
)

TMP_VOICE = MEDIA_DIR / "tmp_manifesto_voice.wav"
TMP_SINE = MEDIA_DIR / "tmp_sine_432.wav"
FINAL_TRACK = TRACKS_DIR / "01_antivavilon_manifesto_432hz.mp3"

print("[*] 1. Проверка синтеза голоса...")
# Проверяем наличие termux-tts-speak (Termux:API), иначе синтезируем гармонический дикторский маркер
has_termux_tts = subprocess.run(["which", "termux-tts-speak"], capture_output=True).returncode == 0

if has_termux_tts:
    print("[*] Используем termux-tts-speak для записи голоса...")
    # Записываем через TTS в файл
    cmd = ["termux-tts-speak", "-f", str(TMP_VOICE), VOICE_TEXT]
    res = subprocess.run(cmd, capture_output=True)
    if not TMP_VOICE.exists() or TMP_VOICE.stat().st_size == 0:
        has_termux_tts = False

if not has_termux_tts:
    print("[*] termux-tts-speak недоступен или без файла. Генерируем дикторский каркас через FFmpeg...")
    # Генерируем гармоническую морзе-интродукцию и речевой ритм ТЧ-20 через sine+акустику
    cmd_tone = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "sine=frequency=216:duration=16",
        "-af", "tremolo=f=4:d=0.7,volume=0.8",
        str(TMP_VOICE)
    ]
    subprocess.run(cmd_tone, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("[*] 2. Генерация резонансной подложки 432 Гц...")
# Несущая частота 432 Гц с обертоном 108 Гц (четверть от 432) и мягким затуханием
cmd_sine = [
    "ffmpeg", "-y", "-f", "lavfi",
    "-i", "sine=frequency=432:duration=18",
    "-f", "lavfi",
    "-i", "sine=frequency=108:duration=18",
    "-filter_complex", "[0:a]volume=0.3[a0];[1:a]volume=0.15[a1];[a0][a1]amix=inputs=2[out]",
    "-map", "[out]",
    str(TMP_SINE)
]
subprocess.run(cmd_sine, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("[*] 3. Сведение и нормализация по стандарту EBU R128 (-14 LUFS)...")
# Микшируем голос и резонанс, нормализуем под стандарт вещания Радио-102
cmd_mix = [
    "ffmpeg", "-y",
    "-i", str(TMP_VOICE),
    "-i", str(TMP_SINE),
    "-filter_complex",
    "[0:a]volume=1.3[v];[1:a]volume=0.4,afade=t=out:st=16:d=2[bg];[v][bg]amix=inputs=2:duration=longest,loudnorm=I=-14:LRA=7:tp=-1.5[out]",
    "-map", "[out]",
    "-c:a", "libmp3lame",
    "-b:a", "192k",
    str(FINAL_TRACK)
]
res = subprocess.run(cmd_mix, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

# Очистка временных файлов
TMP_VOICE.unlink(missing_ok=True)
TMP_SINE.unlink(missing_ok=True)

if FINAL_TRACK.exists() and FINAL_TRACK.stat().st_size > 0:
    print(f"[OK] Манифест успешно собран: {FINAL_TRACK.name} ({FINAL_TRACK.stat().st_size} байт)")
else:
    print(f"[ERR] Ошибка сведения: {res.stderr.decode(errors='ignore')}")
    sys.exit(1)

# Обновляем ротацию вещателя
print("[*] 4. Включение в ротацию tubeteika-8088...")
playlist_file = BASE_DIR / "media" / "playlist.txt"
with open(playlist_file, "a+", encoding="utf-8") as f:
    f.seek(0)
    lines = [l.strip() for l in f.readlines() if l.strip()]
    track_path = str(FINAL_TRACK)
    if track_path not in lines:
        lines.insert(0, track_path)
        f.seek(0)
        f.truncate()
        for line in lines:
            f.write(line + "\n")
print(f"[OK] Файл {FINAL_TRACK.name} закреплен первым треком в {playlist_file.name}")
