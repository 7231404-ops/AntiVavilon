import wave
import numpy as np

sr = 44100
duration = 30.0
n = int(sr * duration)
t = np.linspace(0, duration, n, endpoint=False)

sfx_l = np.zeros(n)
sfx_r = np.zeros(n)

# 1. Sub-Drop Impact на 0:00 (падение частоты со 110 Гц до 32 Гц)
dur_impact = int(2.5 * sr)
t_imp = np.linspace(0, 2.5, dur_impact, endpoint=False)
freq_sweep = np.exp(-t_imp * 2.2) * 80 + 30
phase = 2 * np.pi * np.cumsum(freq_sweep) / sr
env_imp = np.exp(-t_imp * 1.5)
impact_wave = np.sin(phase) * env_imp * 0.95
sfx_l[:dur_impact] += impact_wave
sfx_r[:dur_impact] += impact_wave

# 2. Металлический скрежет автосцепки и сброс воздуха на 12.5 сек
idx_coupler = int(12.5 * sr)
dur_coup = int(1.8 * sr)
t_coup = np.linspace(0, 1.8, dur_coup, endpoint=False)
# Железный лязг (две резонансные частоты 480 Гц и 960 Гц)
metal_clank = (np.sin(2 * np.pi * 480 * t_coup) + 0.6 * np.sin(2 * np.pi * 960 * t_coup)) * np.exp(-t_coup * 8.0)
# Всплеск сброса тормозной магистрали
air_burst = np.random.normal(0, 0.4, dur_coup) * np.exp(-t_coup * 3.5)
coupler_sfx = (metal_clank * 0.6 + air_burst * 0.4)

if idx_coupler + dur_coup < n:
    sfx_l[idx_coupler:idx_coupler + dur_coup] += coupler_sfx * 0.75
    sfx_r[idx_coupler:idx_coupler + dur_coup] += coupler_sfx * 0.85

# Запись SFX дорожки
stereo_sfx = np.empty((n, 2), dtype=np.int16)
stereo_sfx[:, 0] = (np.clip(sfx_l, -1.0, 1.0) * 32767).astype(np.int16)
stereo_sfx[:, 1] = (np.clip(sfx_r, -1.0, 1.0) * 32767).astype(np.int16)

with wave.open('/sdcard/DCIM/cinematic_sfx.wav', 'w') as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(sr)
    f.writeframes(stereo_sfx.tobytes())

print("SFX дорожка сгенерирована!")
