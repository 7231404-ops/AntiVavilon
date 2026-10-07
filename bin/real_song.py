#!/usr/bin/env python3
import math
import struct
import wave
import os
import subprocess

SAMPLE_RATE = 44100

def get_freq(semitones_from_a4):
    return 440.0 * (2.0 ** (semitones_from_a4 / 12.0))

# Ноты мелодии (минорный лад)
D3, E3, F3, G3, A3, Bb3, C4, D4, E4, F4, G4, A4 = [
    get_freq(x) for x in [-19, -17, -16, -14, -12, -11, -9, -7, -5, -4, -2, 0]
]

# Вокальный голос с формантами певца и вибрато
def vocal_note(freq, duration, vibrato_depth=0.025, vibrato_speed=5.2):
    n_samples = int(SAMPLE_RATE * duration)
    buf = []
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        # Плавное нарастание и затухание (дыхание певца)
        attack = min(1.0, t * 15.0)
        release = min(1.0, (duration - t) * 12.0)
        env = attack * release

        # Вибрато (вступает плавно после начала ноты)
        vib_fade = min(1.0, t * 3.0)
        pitch = freq * (1.0 + vibrato_depth * vib_fade * math.sin(2.0 * math.pi * vibrato_speed * t))

        # Форманты человеческого голоса (F1, F2, F3)
        h1 = math.sin(2.0 * math.pi * pitch * t)
        h2 = 0.6 * math.sin(4.0 * math.pi * pitch * t)
        h3 = 0.35 * math.sin(6.0 * math.pi * pitch * t)
        h4 = 0.2 * math.sin(8.0 * math.pi * pitch * t)
        
        val = (h1 + h2 + h3 + h4) * env * 0.35
        buf.append(val)
    return buf

# Аккорд аккомпанемента (тёплое аналоговое пианино/орган)
def pad_chord(freqs, duration):
    n_samples = int(SAMPLE_RATE * duration)
    buf = [0.0] * n_samples
    for f in freqs:
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            env = min(1.0, t * 4.0) * math.exp(-t * 0.8)
            val = (math.sin(2.0 * math.pi * f * t) + 0.3 * math.sin(4.0 * math.pi * f * t)) * env * 0.12
            buf[i] += val
    return buf

print("[*] Синтез полноценной песни «Ночной Костанай»...")

# Партитура мелодии: (нота, длительность в секундах, пауза после ноты)
melody = [
    (D4, 1.2), (F4, 0.8), (E4, 0.8), (D4, 1.4), # Спят ту-пи-ки
    (F4, 1.0), (G4, 0.8), (A4, 1.8),             # и ва-го-ны
    (A4, 0.8), (Bb3, 0.8), (A4, 0.8), (G4, 1.2), # ус-ну-ли
    (F4, 1.0), (E4, 1.0), (D4, 2.5)              # на пу-тях...
]

# Гармония аккордов под вокал
chords = [
    ([D3, F3, A3], 4.2),  # Dm
    ([F3, A3, C4], 3.6),  # F
    ([G3, Bb3, D4], 3.6), # Gm
    ([A3, D4, F4], 4.5)   # Dm финал
]

total_dur = sum(d for _, d in chords)
master_vocal = [0.0] * int(SAMPLE_RATE * total_dur)
master_music = [0.0] * int(SAMPLE_RATE * total_dur)

# Микшируем вокальную линию
cursor = 0
for note, dur in melody:
    samps = vocal_note(note, dur)
    idx = int(cursor * SAMPLE_RATE)
    for i, val in enumerate(samps):
        if idx + i < len(master_vocal):
            master_vocal[idx + i] += val
    cursor += dur

# Микшируем гармонию
cursor = 0
for chord_notes, dur in chords:
    samps = pad_chord(chord_notes, dur)
    idx = int(cursor * SAMPLE_RATE)
    for i, val in enumerate(samps):
        if idx + i < len(master_music):
            master_music[idx + i] += val
    cursor += dur

# Финальное сведение двух дорожек
final_master = []
for v, m in zip(master_vocal, master_music):
    final_master.append(v + m)

raw_path = os.path.expanduser("~/AntiVavilon/audio/song_raw.wav")
out_path = os.path.expanduser("~/AntiVavilon/audio/real_song.wav")
os.makedirs(os.path.dirname(out_path), exist_ok=True)

with wave.open(raw_path, 'w') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    peak = max(abs(x) for x in final_master) or 1.0
    scale = 26000.0 / peak
    wf.writeframes(bytearray([b for s in final_master for b in struct.pack('<h', max(-32767, min(32767, int(s * scale))))]))

# Обработка пространственной реверберацией для ощущения концертного зала
subprocess.run(["sox", raw_path, out_path, "reverb", "45", "60", "90"], check=True)
if os.path.exists(raw_path):
    os.remove(raw_path)

print(f"[+] Песня сведена: {out_path}")
print("[*] Воспроизведение...")
subprocess.run(["termux-media-player", "play", out_path])
