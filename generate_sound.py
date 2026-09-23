import wave
import struct
import numpy as np

sr = 44100
duration = 30.0
num_samples = int(sr * duration)
t = np.linspace(0, duration, num_samples, endpoint=False)

# 1. Низкочастотный рокот дизеля (35 Гц + 70 Гц + 105 Гц)
engine = 0.4 * np.sin(2 * np.pi * 35 * t) + 0.25 * np.sin(2 * np.pi * 70 * t) + 0.15 * np.sin(2 * np.pi * 105 * t)
engine *= (1.0 + 0.15 * np.sin(2 * np.pi * 1.5 * t))

# 2. Металлический перестук колес (серии импульсов на 850 Гц)
bpm = 110
strike_times = np.arange(0, duration, 60.0 / bpm)
clicks = np.zeros_like(t)

dur1 = int(0.04 * sr)
t_click = np.linspace(0, 0.04, dur1, endpoint=False)
env1 = np.exp(-np.linspace(0, 10, dur1))
tone1 = np.sin(2 * np.pi * 850 * t_click) * env1

for st in strike_times:
    idx = int(st * sr)
    if idx < num_samples:
        clicks[idx:min(idx + dur1, num_samples)] += tone1[:min(dur1, num_samples - idx)] * 0.5
        idx2 = idx + int(0.12 * sr)
        if idx2 < num_samples:
            clicks[idx2:min(idx2 + dur1, num_samples)] += tone1[:min(dur1, num_samples - idx2)] * 0.35

# 3. Воздушный шум перрона
noise = np.random.normal(0, 0.05, num_samples)
b_noise = np.convolve(noise, np.ones(20)/20, mode='same')

# Сведение слоев
mix = engine + clicks + b_noise
max_val = np.max(np.abs(mix))
if max_val > 0:
    mix = (mix / max_val) * 0.85

# Запись в 16-битный WAV встроенным модулем wave
pcm = (mix * 32767).astype(np.int16)
with wave.open('/sdcard/DCIM/new_generated_audio.wav', 'w') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(sr)
    f.writeframes(pcm.tobytes())

print("Аудиофайл успешно сгенерирован (без scipy)!")
