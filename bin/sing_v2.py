#!/usr/bin/env python3
import subprocess
import os

tmp_dir = os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp")
os.makedirs(tmp_dir, exist_ok=True)

# Сетка: (текст, pitch 0-99, speed)
score = [
    ("спяят", 45, 100),
    ("ту-пиии-киии", 65, 110),
    ("и ва-гооо-ны", 55, 110),
    ("ус-нууу-лиии", 35, 90),
    ("рееель-сыыы", 48, 100),
    ("блееес-тяяят", 72, 115),
    ("под ноч-нооой", 58, 105),
    ("лу-нооооой", 40, 85)
]

print("[*] Синтез партии через формантную матрицу...")

wav_parts = []
for idx, (syllable, pitch, speed) in enumerate(score):
    part_file = os.path.join(tmp_dir, f"part_{idx}.wav")
    cmd = [
        "espeak",
        "-v", "ru",
        "-p", str(pitch),
        "-s", str(speed),
        "-w", part_file,
        syllable
    ]
    subprocess.run(cmd, check=True)
    wav_parts.append(part_file)

final_wav = os.path.expanduser("~/AntiVavilon/song.wav")

# Склейка через sox с добавлением объема (reverb)
sox_cmd = ["sox"] + wav_parts + [final_wav, "reverb", "40", "50", "90"]
subprocess.run(sox_cmd, check=True)

# Удаление временных кусков
for f in wav_parts:
    if os.path.exists(f):
        os.remove(f)

print(f"[+] Партия собрана: {final_wav}")
print("[*] Воспроизведение...")

# Воспроизведение через play-audio (termux-api) или mpv
subprocess.run(["play-audio", final_wav])
