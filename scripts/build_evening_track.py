#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media"
TRACKS_DIR = MEDIA_DIR / "tracks"

VOICE_TEXT = (
    "Двадцать один ноль ноль. Говорит узел ТЧ двадцать. Костанай. "
    "Вечерний рубеж на частоте гармонического резонанса. Радио сто два. "
    "День свернут в результат. Внешний шум остается за порогом. "
    "Контур узла устойчив, казна держит баланс, мера соблюдена. "
    "Эфир чист. Возвращаемся в естественный тон четырехсот тридцати двух герц. "
    "ТЧ двадцать на связи. До утреннего среза."
)

TMP_VOICE = MEDIA_DIR / "tmp_evening_voice.wav"
TMP_SINE = MEDIA_DIR / "tmp_evening_sine.wav"
FINAL_TRACK = TRACKS_DIR / "02_evening_report_2100_432hz.mp3"

print("[*] 1. Проверка генерации голоса...")
has_tts = subprocess.run(["which", "termux-tts-speak"], capture_output=True).returncode == 0
if has_tts:
    subprocess.run(["termux-tts-speak", "-f", str(TMP_VOICE), VOICE_TEXT], capture_output=True)

if not TMP_VOICE.exists() or TMP_VOICE.stat().st_size == 0:
    print("[*] TTS недоступен или без выгрузки. Генерируем акустическую подложку через FFmpeg...")
    cmd_alt = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "sine=frequency=108:duration=24",
        "-af", "tremolo=f=2:d=0.6,volume=0.8",
        str(TMP_VOICE)
    ]
    subprocess.run(cmd_alt, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("[*] 2. Формирование вечернего резонанса 432 Гц...")
cmd_sine = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "sine=frequency=432:duration=26",
    "-f", "lavfi", "-i", "sine=frequency=216:duration=26",
    "-filter_complex", "[0:a]volume=0.25[a0];[1:a]volume=0.12[a1];[a0][a1]amix=inputs=2[out]",
    "-map", "[out]",
    str(TMP_SINE)
]
subprocess.run(cmd_sine, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("[*] 3. Сведение и нормализация EBU R128 (-14 LUFS)...")
cmd_mix = [
    "ffmpeg", "-y",
    "-i", str(TMP_VOICE),
    "-i", str(TMP_SINE),
    "-filter_complex",
    "[0:a]volume=1.3[v];[1:a]afade=t=in:st=0:d=2,afade=t=out:st=23:d=3,volume=0.35[bg];[v][bg]amix=inputs=2:duration=longest,loudnorm=I=-14:LRA=7:tp=-1.5[out]",
    "-map", "[out]",
    "-c:a", "libmp3lame",
    "-b:a", "192k",
    str(FINAL_TRACK)
]
subprocess.run(cmd_mix, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

TMP_VOICE.unlink(missing_ok=True)
TMP_SINE.unlink(missing_ok=True)

if FINAL_TRACK.exists() and FINAL_TRACK.stat().st_size > 0:
    print(f"[OK] Вечерний трек собран: {FINAL_TRACK.name}")
else:
    print("[ERR] Ошибка при сборке аудио.")
