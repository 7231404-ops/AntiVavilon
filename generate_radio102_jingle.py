#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiVavilon TCH-20 // Acoustic Production Subsystem
Скрипт генерации эфирного джингла «Радио-102 Костанай» (432 Гц, -14 LUFS).
"""

import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media"
JINGLE_DIR = MEDIA_DIR / "jingles"
CACHE_DIR = MEDIA_DIR / "cache"

for p in [JINGLE_DIR, CACHE_DIR]:
    p.mkdir(parents=True, exist_ok=True)

OUT_FILE = JINGLE_DIR / "jingle_radio102_432hz.mp3"
TEMP_VOICE = CACHE_DIR / "raw_voice.mp3"
TEMP_TONE = CACHE_DIR / "tone_432.wav"

JINGLE_TEXT = (
    "В эфире Радио сто два, Костанай. Природный резонанс, четыреста тридцать два герца. "
    "Автономный узел вещания Тэ-Че двадцать."
)

def run_cmd(cmd):
    res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        print(f"[-] Ошибка выполнения: {cmd}\n{res.stderr.decode('utf-8', errors='ignore')}")
        return False
    return True

print("[1/4] 🎙 Синтез дикторского голоса...")
# Пробуем через edge-tts, при отсутствии сети/модуля откатываемся на offline ffmpeg flite/espeak
tts_done = False
try:
    import edge_tts
    import asyncio

    async def _synth():
        comm = edge_tts.Communicate(JINGLE_TEXT, voice="ru-RU-DmitryNeural", rate="-4%", pitch="-2Hz")
        await comm.save(str(TEMP_VOICE))

    asyncio.run(_synth())
    tts_done = True
    print("   [+] Использован нейро-голос edge-tts (DmitryNeural)")
except Exception:
    pass

if not tts_done:
    print("   [*] Резервный оффлайн-синтез через espeak/ffmpeg...")
    run_cmd(f'espeak -v ru -s 130 "{JINGLE_TEXT}" -w "{TEMP_VOICE}.wav" && ffmpeg -y -i "{TEMP_VOICE}.wav" "{TEMP_VOICE}"')

print("[2/4] 🎛 Синтез базового гармонического резонанса 432 Гц (15 сек)...")
# Создаем 15-секундный бинаурально-смягченный синусоидальный тон с плавным fade in/out
tone_cmd = (
    f'ffmpeg -y -f lavfi -i "sine=frequency=432:sample_rate=44100:duration=15" '
    f'-af "volume=0.22,afade=t=in:ss=0:d=2.5,afade=t=out:st=12.5:d=2.5" '
    f'"{TEMP_TONE}"'
)
run_cmd(tone_cmd)

print("[3/4] 🎚 Сведение, наложение пространственного эха и подгонка хронометража...")
# Обработка голоса: эквалайзер, лёгкая реверберация, центровка, наложение на 432 Гц подложку
mix_cmd = (
    f'ffmpeg -y -i "{TEMP_TONE}" -i "{TEMP_VOICE}" -filter_complex '
    f'"[1:a]adelay=1200|1200,aecho=0.8:0.6:30|50:0.25|0.15,volume=1.8[v];'
    f'[0:a][v]amix=inputs=2:duration=first:dropout_transition=2[mixed];'
    f'[mixed]loudnorm=I=-14:TP=-1.5:LRA=7[out]" '
    f'-map "[out]" -b:a 192k -t 15 "{OUT_FILE}"'
)
run_cmd(mix_cmd)

# Очистка временных файлов
for temp_f in [TEMP_VOICE, TEMP_TONE, Path(f"{TEMP_VOICE}.wav")]:
    if temp_f.exists():
        temp_f.unlink()

if OUT_FILE.exists() and OUT_FILE.stat().st_size > 0:
    print("==================================================")
    print(f"✅ ДЖИНГЛ СМОНТИРОВАН И СОХРАНЁН:")
    print(f"   Файл: {OUT_FILE}")
    print(f"   Размер: {OUT_FILE.stat().st_size // 1024} КБ")
    print(f"   Параметры: 15.0 сек | 432 Гц | -14 LUFS")
    print("==================================================")
else:
    print("[-] Ошибка сборки финального файла.")
