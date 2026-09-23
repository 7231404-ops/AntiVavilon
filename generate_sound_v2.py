import wave
import numpy as np

sr = 44100
duration = 30.0
num_samples = int(sr * duration)
t = np.linspace(0, duration, num_samples, endpoint=False)

# 1. Дизель с нелинейным насыщением (гармоники железа)
raw_engine = (
    0.35 * np.sin(2 * np.pi * 37 * t) +
    0.25 * np.sin(2 * np.pi * 74 * t) +
    0.15 * np.sin(2 * np.pi * 111 * t) +
    0.10 * np.sin(2 * np.pi * 148 * t)
)
# Модуляция оборотов и сатурация через гиперболический тангенс
raw_engine *= (1.0 + 0.12 * np.sin(2 * np.pi * 1.2 * t))
engine = np.tanh(raw_engine * 1.8) * 0.45

# 2. Перестук колес с временным джиттером и обертонами
bpm = 104
base_interval = 60.0 / bpm
strike_times = []
cur_t = 0.2
while cur_t < duration:
    strike_times.append(cur_t)
    cur_t += base_interval + np.random.uniform(-0.015, 0.015)

clicks = np.zeros_like(t)
dur_hit = int(0.045 * sr)
t_hit = np.linspace(0, 0.045, dur_hit, endpoint=False)
env = np.exp(-t_hit * 120)

# Сложный спектр удара: металл (620 Гц + 1240 Гц) с фазовым сдвигом
strike_wave = (0.7 * np.sin(2 * np.pi * 620 * t_hit) + 0.3 * np.sin(2 * np.pi * 1240 * t_hit)) * env

for st in strike_times:
    idx = int(st * sr)
    if idx < num_samples:
        clicks[idx:min(idx + dur_hit, num_samples)] += strike_wave[:min(dur_hit, num_samples - idx)] * 0.6
        # Второй удар тележки с микрозадержкой
        offset = int(sr * (0.13 + np.random.uniform(-0.005, 0.005)))
        idx2 = idx + offset
        if idx2 < num_samples:
            clicks[idx2:min(idx2 + dur_hit, num_samples)] += strike_wave[:min(dur_hit, num_samples - idx2)] * 0.42

# 3. Сбросы пневматики (магистраль тормозов)
air = np.zeros_like(t)
for air_t in [4.5, 11.2, 18.7, 25.3]:
    idx_a = int(air_t * sr)
    dur_a = int(1.4 * sr)
    if idx_a + dur_a < num_samples:
        noise_burst = np.random.normal(0, 0.18, dur_a)
        env_a = np.sin(np.linspace(0, np.pi, dur_a)) ** 2
        air[idx_a:idx_a + dur_a] += noise_burst * env_a

# Общий фоновый шум платформы
bg_noise = np.convolve(np.random.normal(0, 0.03, num_samples), np.ones(15)/15, mode='same')

# Сведение и мягкое лимитирование
mix = engine + clicks + air + bg_noise
mix = np.tanh(mix * 1.2) * 0.85

pcm = (mix * 32767).astype(np.int16)
with wave.open('/sdcard/DCIM/station_sound_v2.wav', 'w') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(sr)
    f.writeframes(pcm.tobytes())

print("V2 сгенерирован: сатурация, джиттер и пневматика готовы.")
