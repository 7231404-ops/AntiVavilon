#!/usr/bin/env python3
import math
import struct
import wave
import os
import subprocess

SAMPLE_RATE = 44100
BPM = 100
BEAT = 60.0 / BPM  # ~0.6 сек

def note_freq(semitones_from_a4):
    return 440.0 * (2.0 ** (semitones_from_a4 / 12.0))

# Ноты (полутоны от A4=440Hz):
N_D3 = note_freq(-19)
N_F3 = note_freq(-16)
N_G3 = note_freq(-14)
N_A3 = note_freq(-12)
N_C4 = note_freq(-9)
N_D4 = note_freq(-7)
N_E4 = note_freq(-5)
N_F4 = note_freq(-4)
N_G4 = note_freq(-2)
N_A4 = note_freq(0)

def generate_vocal_tone(freq, duration, vowel='a', vibrato=True):
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    # Формантные коэффициенты для гласных звуков
    formants = {
        'a': [1.0, 0.8, 0.6, 0.3],
        'o': [1.0, 0.5, 0.2, 0.1],
        'u': [1.0, 0.3, 0.1, 0.05],
        'i': [1.0, 0.2, 0.5, 0.7],
        'e': [1.0, 0.7, 0.4, 0.2]
    }.get(vowel, [1.0, 0.5, 0.2])

    for i in range(num_samples):
        t = i / SAMPLE_RATE
        # Огибающая (ADSR атака и спад)
        env = min(1.0, t * 25.0) * min(1.0, (duration - t) * 20.0)
        
        # Вокальное вибрато (~5.5 Гц)
        vib = math.sin(2.0 * math.pi * 5.5 * t) * (0.02 * freq) if vibrato and t > 0.1 else 0
        current_freq = freq + vib
        
        # Сложение гармоник
        val = 0.0
        for h_idx, amp in enumerate(formants):
            val += amp * math.sin(2.0 * math.pi * current_freq * (h_idx + 1) * t)
            
        samples.append(val * env * 0.35)
    return samples

def generate_kick(duration):
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        f = 120.0 * math.exp(-t * 25.0) + 35.0
        env = math.exp(-t * 12.0)
        val = math.sin(2.0 * math.pi * f * t) * env
        samples.append(val * 0.55)
    return samples

def generate_snare(duration):
    import random
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 18.0)
        noise = (random.random() * 2.0 - 1.0)
        tone = math.sin(2.0 * math.pi * 180.0 * t) * 0.3
        samples.append((noise * 0.7 + tone) * env * 0.35)
    return samples

def generate_bass(freq, duration):
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        env = min(1.0, t * 30.0) * math.exp(-t * 3.0)
        val = math.sin(2.0 * math.pi * freq * t) + 0.3 * math.sin(2.0 * math.pi * freq * 2.0 * t)
        samples.append(val * env * 0.28)
    return samples

print("[*] Рендеринг музыкально-вокальной дорожки (100 BPM)...")

total_beats = 16
total_duration = total_beats * (BEAT / 2.0)
total_samples = int(SAMPLE_RATE * (total_duration + 1.5))
master = [0.0] * total_samples

def mix_track(samples, start_time):
    start_idx = int(start_time * SAMPLE_RATE)
    for i, s in enumerate(samples):
        if start_idx + i < len(master):
            master[start_idx + i] += s

# 1. Ритм-секция (бочка + снейр + бас)
step_time = BEAT / 2.0
bass_notes = [N_D3, N_D3, N_F3, N_G3, N_D3, N_D3, N_C4, N_A3]

for step in range(total_beats):
    t = step * step_time
    if step % 2 == 0:
        mix_track(generate_kick(0.35), t)
    else:
        mix_track(generate_snare(0.25), t)
    
    b_note = bass_notes[(step // 2) % len(bass_notes)]
    mix_track(generate_bass(b_note, step_time * 0.9), t)

# 2. Вокальная партия (нота, длительность в долях шага, гласная, старт)
# Мелодия: Спят (Ре) - ту-пи-ки (Фа-Соль-Ля) - и ва-го-ны (Ля-Соль-Фа) - ус-ну-ли (Ми-Ре)
vocal_score = [
    (N_D4, 1.5, 'a', 0.0),    # Спят
    (N_F4, 0.8, 'u', 2.0),    # ту-
    (N_G4, 0.8, 'i', 3.0),    # пи-
    (N_A4, 1.8, 'i', 4.0),    # ки-и
    (N_A4, 0.8, 'i', 6.0),    # и
    (N_G4, 0.8, 'o', 7.0),    # ва-
    (N_F4, 1.5, 'o', 8.0),    # го-ны
    (N_E4, 1.0, 'u', 10.0),   # ус-
    (N_D4, 2.5, 'i', 11.5),   # ну-ли...
]

for note, dur_steps, vowel, start_step in vocal_score:
    dur_sec = dur_steps * step_time
    t_start = start_step * step_time
    vocal_wave = generate_vocal_tone(note, dur_sec, vowel=vowel, vibrato=True)
    mix_track(vocal_wave, t_start)

# 3. Финализация в сырой WAV
raw_wav = os.path.expanduser("~/AntiVavilon/raw_beat.wav")
out_wav = os.path.expanduser("~/AntiVavilon/song_beat.wav")

with wave.open(raw_wav, 'w') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    
    max_amp = max(abs(x) for x in master) or 1.0
    scale = 26000.0 / max_amp
    
    packed = bytearray()
    for s in master:
        val = int(s * scale)
        val = max(-32767, min(32767, val))
        packed.extend(struct.pack('<h', val))
    wf.writeframes(packed)

# 4. Наложение реверберации через SoX
subprocess.run([
    "sox", raw_wav, out_wav, "reverb", "35", "50", "85"
], check=True)

if os.path.exists(raw_wav):
    os.remove(raw_wav)

print(f"[+] Музыкальный трек готов: {out_wav}")
print("[*] Воспроизведение...")

# Проигрываем через плеер Android
subprocess.run(["termux-media-player", "play", out_wav])
