import wave
import numpy as np

sr = 44100
duration = 30.0
n = int(sr * duration)
t = np.linspace(0, duration, n, endpoint=False)

# 1. Дизель + турбина: турбулентный рокот вместо чистых синусов
raw_sub = np.random.normal(0, 1.0, n)
# Интегрирование для получения коричневого/тяжелого шума
sub_rumble = np.cumsum(raw_sub)
sub_rumble = sub_rumble - np.mean(sub_rumble)
sub_rumble /= np.max(np.abs(sub_rumble))

# Медленная модуляция тяги
motor_lfo = (1.0 + 0.25 * np.sin(2 * np.pi * 0.8 * t) + 0.15 * np.sin(2 * np.pi * 1.7 * t))
diesel = np.tanh(sub_rumble * 3.5) * motor_lfo * 0.4

# 2. Удары колес: широкополосный металлический импульс (транзиент)
bpm = 102
base_step = 60.0 / bpm
cur = 0.3
clicks_l = np.zeros(n)
clicks_r = np.zeros(n)

dur_c = int(0.06 * sr)
t_c = np.linspace(0, 0.06, dur_c, endpoint=False)

# Резонансный металлический отклик рельса
metal_ring = (
    0.5 * np.sin(2 * np.pi * 540 * t_c) * np.exp(-t_c * 90) +
    0.3 * np.sin(2 * np.pi * 1120 * t_c) * np.exp(-t_c * 140) +
    0.2 * np.sin(2 * np.pi * 2450 * t_c) * np.exp(-t_c * 220)
)
# Резкий транзиентный щелчок в начале удара
click_transient = np.random.normal(0, 0.8, dur_c) * np.exp(-t_c * 400)
wheel_hit = (metal_ring + click_transient)

while cur < duration - 1.0:
    idx = int(cur * sr)
    # Первый удар оси
    dur_actual = min(dur_c, n - idx)
    clicks_l[idx:idx + dur_actual] += wheel_hit[:dur_actual] * 0.7
    clicks_r[idx:idx + dur_actual] += wheel_hit[:dur_actual] * 0.5
    
    # Второй удар (задняя тележка) с небольшим разбросом
    gap = int(sr * (0.14 + np.random.uniform(-0.008, 0.008)))
    idx2 = idx + gap
    if idx2 + dur_actual < n:
        clicks_l[idx2:idx2 + dur_actual] += wheel_hit[:dur_actual] * 0.45
        clicks_r[idx2:idx2 + dur_actual] += wheel_hit[:dur_actual] * 0.65
        
    cur += base_step + np.random.uniform(-0.02, 0.02)

# 3. Сброс давления пневматики
air_l = np.zeros(n)
air_r = np.zeros(n)
for t_blow in [5.2, 13.8, 22.4]:
    idx_b = int(t_blow * sr)
    dur_b = int(1.8 * sr)
    if idx_b + dur_b < n:
        burst = np.random.normal(0, 0.22, dur_b) * (np.sin(np.linspace(0, np.pi, dur_b)) ** 1.5)
        air_l[idx_b:idx_b + dur_b] += burst * 0.8
        air_r[idx_b:idx_b + dur_b] += burst * 0.5

# Сведение в честное стерео
left = diesel + clicks_l + air_l
right = diesel + clicks_r + air_r

# Мягкая компрессия
left = np.tanh(left * 1.4) * 0.85
right = np.tanh(right * 1.4) * 0.85

stereo = np.empty((n, 2), dtype=np.int16)
stereo[:, 0] = (left * 32767).astype(np.int16)
stereo[:, 1] = (right * 32767).astype(np.int16)

with wave.open('/sdcard/DCIM/station_sound_v3.wav', 'w') as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(sr)
    f.writeframes(stereo.tobytes())

print("V3: Стерео-синтез с импульсными транзиентами и турбулентным рокотом завершен.")
