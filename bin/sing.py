#!/usr/bin/env python3
import subprocess
import time

# Мелодия: (слово, pitch, rate, пауза_сек)
song = [
    ("Спят", 1.0, 0.8, 0.1),
    ("ту-пи-ки", 1.3, 0.9, 0.15),
    ("и ва-го-ны", 1.15, 0.8, 0.1),
    ("ус-ну-ли", 0.85, 0.6, 0.3),
    ("Рель-сы", 1.0, 0.8, 0.1),
    ("блес-тят", 1.4, 0.85, 0.15),
    ("под лу-ной", 0.9, 0.7, 0.4)
]

for word, pitch, rate, pause in song:
    cmd = [
        "termux-tts-speak",
        "-l", "ru",
        "-p", str(pitch),
        "-r", str(rate),
        word
    ]
    subprocess.run(cmd)
    time.sleep(pause)

print("Вокальная партия завершена.")
