import math
import struct
import wave
import os

os.makedirs(os.path.expanduser('~/AntiVavilon/tracks'), exist_ok=True)
tracks = [
    ("track_steppe_432.wav", [216, 288, 324, 384, 432, 486]),
    ("track_night_campfire.wav", [162, 216, 256, 324, 384, 432]),
    ("track_evening_ethno.wav", [144, 216, 288, 324, 432, 576])
]

sample_rate = 44100
duration = 45 # 45 секунд на трек

for fname, notes in tracks:
    path = os.path.expanduser(f'~/AntiVavilon/tracks/{fname}')
    with wave.open(path, 'w') as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        
        num_samples = duration * sample_rate
        for i in range(num_samples):
            t = i / sample_rate
            # Плавная смена нот пентатоники + гармоники 432 Гц (без шума)
            note = notes[int(t * 1.5) % len(notes)]
            
            # Основной тон + обертон + мягкий бас
            s1 = 0.4 * math.sin(2 * math.pi * note * t)
            s2 = 0.2 * math.sin(2 * math.pi * (note * 1.5) * t)
            bass = 0.25 * math.sin(2 * math.pi * 108 * t) # чистый суб-бас 108 Гц
            
            # Плавная модуляция громкости (дыхание)
            envelope = 0.5 + 0.5 * math.sin(2 * math.pi * 0.2 * t)
            val = int(32767 * (s1 + s2 + bass) * envelope * 0.7)
            
            # Стерео с легким панорамированием
            left = val
            right = int(val * (0.8 + 0.2 * math.sin(2 * math.pi * 0.5 * t)))
            wav.writeframes(struct.pack('<hh', left, right))
            
print("✅ Этно-треки успешно сгенерированы в ~/AntiVavilon/tracks/")
