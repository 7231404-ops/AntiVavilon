#!/usr/bin/env python3
import os
import subprocess
import time

tmp_dir = os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp")
os.makedirs(tmp_dir, exist_ok=True)
chime_wav = os.path.join(tmp_dir, "station_chime.wav")

print("[1/3] Генерация вокзального перезвона (колокольный аккорд)...")
# Фа-мажор септаккорд (F4 -> A4 -> C5 -> E5)
notes = [
    (349.23, 0.40), # Фа
    (440.00, 0.40), # Ля
    (523.25, 0.45), # До
    (659.25, 0.90)  # Ми
]

note_files = []
for i, (freq, dur) in enumerate(notes):
    n_file = os.path.join(tmp_dir, f"n_{i}.wav")
    cmd = [
        "sox", "-n", "-r", "44100", "-c", "2", n_file,
        "synth", str(dur), "pluck", str(freq),
        "vol", "0.7"
    ]
    subprocess.run(cmd, check=True)
    note_files.append(n_file)

# Склейка колоколов с реверберацией вокзального зала
subprocess.run(
    ["sox"] + note_files + [chime_wav, "reverb", "40", "50", "100", "vol", "0.85"],
    check=True
)

for f in note_files:
    if os.path.exists(f):
        os.remove(f)

print("[2/3] Звучит джингл станции...")
subprocess.run(["termux-media-player", "play", chime_wav], check=True)

# Даем колоколам отзвучать перед диктором
time.sleep(2.3)

print("[3/3] Голосовое оповещение диспетчера (Google TTS)...")
phrase = "Внимание! Станция Костанай. Первый погрузочный путь занят. Контур Анти-Вавилон стабилен."
subprocess.run([
    "termux-tts-speak",
    "-l", "ru",
    "-p", "1.0",
    "-r", "0.95",
    phrase
], check=True)

print("[+] Оповещение завершено.")
