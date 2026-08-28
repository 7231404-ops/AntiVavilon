#!/usr/bin/env python3
import numpy as np
import wave
import struct
import math

# Параметры
SAMPLE_RATE = 44100
DURATION = 480  # 8 минут
BPM = 124
BEAT_DUR = 60 / BPM  # длительность одной четверти в секундах

# Мелодия «Адай» (частоты, длительности в долях от четверти)
melody_notes = [
    (391.995, 0.5), (440.0, 0.5), (493.883, 0.5), (523.251, 0.5),
    (587.33, 0.5), (659.255, 0.5), (587.33, 0.5), (523.251, 0.5),
    (493.883, 0.5), (440.0, 0.5), (391.995, 0.5), (349.228, 0.5),
    (391.995, 0.5), (440.0, 0.5), (493.883, 0.5), (523.251, 0.5),
    (587.33, 0.5), (659.255, 0.5), (698.456, 0.5), (783.991, 0.5),
    (698.456, 0.5), (659.255, 0.5), (587.33, 0.5), (523.251, 0.5),
    (493.883, 0.5), (440.0, 0.5), (391.995, 0.5), (349.228, 0.5),
    (391.995, 0.5), (440.0, 0.5), (493.883, 0.5), (523.251, 0.5)
]

def envelope(attack, decay, sustain_level, release, total_samples, sample_rate):
    """Простая ADSR-огибающая"""
    n_attack = int(attack * sample_rate)
    n_decay = int(decay * sample_rate)
    n_release = int(release * sample_rate)
    n_sustain = total_samples - n_attack - n_decay - n_release
    if n_sustain < 0:
        n_sustain = 0
        n_release = total_samples - n_attack - n_decay

    env = np.ones(total_samples) * sustain_level
    if n_attack > 0:
        env[:n_attack] = np.linspace(0, 1, n_attack)
    if n_decay > 0:
        env[n_attack:n_attack+n_decay] = np.linspace(1, sustain_level, n_decay)
    if n_release > 0 and n_attack+n_decay+n_sustain < total_samples:
        env[-n_release:] = np.linspace(sustain_level, 0, n_release)
    return env

def add_note(waveform, start_sample, freq, duration_sec, amplitude=0.7):
    """Добавляет ноту с огибающей в массив"""
    n_samples = int(duration_sec * SAMPLE_RATE)
    if n_samples == 0:
        return
    t = np.linspace(0, duration_sec, n_samples, endpoint=False)
    tone = np.sin(2 * np.pi * freq * t)
    adsr = envelope(0.01, 0.05, 0.6, 0.1, n_samples, SAMPLE_RATE)
    tone = tone * adsr * amplitude
    end_sample = start_sample + n_samples
    if end_sample > len(waveform):
        end_sample = len(waveform)
        tone = tone[:end_sample-start_sample]
    waveform[start_sample:end_sample] += tone

def add_kick(waveform, start_sample, amplitude=0.8):
    """Бочка: низкая частота с быстрым затуханием"""
    dur = 0.2  # секунды
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 60 * np.exp(-t * 20)  # падающая частота
    tone = np.sin(2 * np.pi * freq * t) * np.exp(-t * 15) * amplitude
    end_sample = start_sample + n
    if end_sample > len(waveform):
        end_sample = len(waveform)
        tone = tone[:end_sample-start_sample]
    waveform[start_sample:end_sample] += tone

def add_hihat(waveform, start_sample, amplitude=0.4):
    """Хэт: высокочастотный шум"""
    dur = 0.05
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = np.random.uniform(-1, 1, n)
    tone = noise * np.exp(-t * 60) * amplitude
    end_sample = start_sample + n
    if end_sample > len(waveform):
        end_sample = len(waveform)
        tone = tone[:end_sample-start_sample]
    waveform[start_sample:end_sample] += tone

# Инициализация
total_samples = int(DURATION * SAMPLE_RATE)
audio = np.zeros(total_samples, dtype=np.float64)

# Расстановка нот мелодии (каждые 2 четверти начинается новый цикл)
note_start = 0.0
for note_freq, note_dur in melody_notes:
    start_sample = int(note_start * SAMPLE_RATE)
    dur_sec = note_dur * BEAT_DUR
    add_note(audio, start_sample, note_freq, dur_sec, amplitude=0.6)
    note_start += dur_sec

# Ритм: kick на каждую четверть, hi-hat на 2-ю и 4-ю
for beat in range(int(DURATION / BEAT_DUR)):
    time = beat * BEAT_DUR
    start_sample = int(time * SAMPLE_RATE)
    if beat % 4 == 0 or beat % 4 == 2:  # сильные доли — бочка
        add_kick(audio, start_sample)
    else:  # слабые — хэт
        add_hihat(audio, start_sample)

# Нормализация до пика -1 дБ
peak = np.max(np.abs(audio))
if peak > 0:
    audio = audio / peak * 0.9  # пик -0.9 (-1 дБ)

# Преобразование в int16
audio_int16 = np.int16(audio * 32767)

# Запись WAV 16-bit, моно, 44100 Гц
with wave.open('aday_124_temp.wav', 'w') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)  # 16-bit = 2 байта
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(audio_int16.tobytes())

print("WAV создан: aday_124_temp.wav (перекодируем в 24-bit...)")
