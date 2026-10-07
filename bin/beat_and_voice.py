#!/usr/bin/env python3
import math
import struct
import wave
import os
import subprocess
import time

SAMPLE_RATE = 44100
BPM = 96
BEAT = 60.0 / BPM  # длительность доли ~0.625 сек

def note_freq(semitones_from_a4):
    return 440.0 * (2.0 ** (semitones_from_a4 / 12.0))

N_D3 = note_freq(-19)
N_F3 = note_freq(-16)
N_G3 = note_freq(-14)
N_A3 = note_freq(-12)
N_D4 = note_freq(-7)
N_F4 = note_freq(-4)
N_A4 = note_freq(0)

def generate_kick(duration):
    num = int(SAMPLE_RATE * duration)
    return [math.sin(2.0 * math.pi * (130.0 * math.exp(-i/SAMPLE_RATE * 24.0) + 38.0) * (i/SAMPLE_RATE)) * math.exp(-i/SAMPLE_RATE * 11.0) * 0.6 for i in range(num)]

def generate_snare(duration):
    import random
    num = int(SAMPLE_RATE * duration)
    return [( (random.random() * 2.0 - 1.0) * 0.7 + math.sin(2.0 * math.pi * 190.0 * (i/SAMPLE_RATE)) * 0.3 ) * math.exp(-i/SAMPLE_RATE * 17.0) * 0.35 for i in range(num)]

def generate_bass(freq, duration):
    num = int(SAMPLE_RATE * duration)
    return [(math.sin(2.0 * math.pi * freq * (i/SAMPLE_RATE)) + 0.3 * math.sin(4.0 * math.pi * freq * (i/SAMPLE_RATE))) * min(1.0, (i/SAMPLE_RATE) * 30.0) * math.exp(-(i/SAMPLE_RATE) * 3.2) * 0.35 for i in range(num)]

def generate_bell(freq, duration):
    num = int(SAMPLE_RATE * duration)
    return [math.sin(2.0 * math.pi * freq * (i/SAMPLE_RATE)) * math.exp(-(i/SAMPLE_RATE) * 4.0) * 0.2 for i in range(num)]

print("[1/3] Рендеринг инструментального минуса (96 BPM)...")

total_steps = 32  # 16 ударов сетки
step_time = BEAT / 2.0
total_duration = total_steps * step_time + 1.0
master = [0.0] * int(SAMPLE_RATE * total_duration)

def mix(samples, start_t):
    start = int(start_t * SAMPLE_RATE)
    for i, s in enumerate(samples):
        if start + i < len(master):
            master[start + i] += s

bass_prog = [N_D3, N_D3, N_F3, N_G3, N_D3, N_D3, N_F3, N_A3]

for s in range(total_steps):
    t = s * step_time
    if s % 2 == 0:
        mix(generate_kick(0.35), t)
    else:
        mix(generate_snare(0.25), t)
        
    b = bass_prog[(s // 2) % len(bass_prog)]
    mix(generate_bass(b, step_time * 0.95), t)
    
    if s % 4 == 0:
        mix(generate_bell(N_A4, 0.8), t)
    elif s % 4 == 2:
        mix(generate_bell(N_F4, 0.8), t)

# Сборка WAV
out_wav = os.path.expanduser("~/AntiVavilon/track_instrumental.wav")
with wave.open(out_wav, 'w') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    scale = 26000.0 / (max(abs(x) for x in master) or 1.0)
    wf.writeframes(bytearray([b for s in master for b in struct.pack('<h', max(-32767, min(32767, int(s * scale))))]))

print(f"[+] Минус собран: {out_wav}")
print("[2/3] Запуск инструментала...")
subprocess.Popen(["termux-media-player", "play", out_wav])

# Пауза на 2 такта (вступление бита перед голосом)
time.sleep(step_time * 4)

print("[3/3] Диктор зачитывает партию под ритм...")

lines = [
    ("Спят тупики, и вагоны уснули.", 1.8),
    ("Рельсы блестят под холодной луной.", 2.0),
    ("Станция дышит в ночном карауле,", 1.8),
    ("Спит Костанай за надежной стеной.", 2.2)
]

for text, wait_time in lines:
    subprocess.run([
        "termux-tts-speak",
        "-l", "ru",
        "-p", "1.0",
        "-r", "0.92",
        text
    ])
    time.sleep(wait_time)

print("[+] Композиция завершена.")
