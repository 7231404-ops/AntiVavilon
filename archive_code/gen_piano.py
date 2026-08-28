#!/usr/bin/env python3
import math
import struct
import wave
import os

def gen_piano_chord():
    sample_rate = 44100
    duration = 4.0  # 4 секунды звучания
    num_samples = int(sample_rate * duration)
    
    # Ноты джазового аккорда Cmaj7 (C4, E4, G4, B4) в Герцах
    freqs = [261.63, 329.63, 392.00, 493.88]
    
    os.makedirs("music", exist_ok=True)
    out_path = "music/pure_piano_jazz.wav"
    
    audio_data = []
    
    print("🎹 Математический синтез физической модели струн пианино...")
    
    for i in range(num_samples):
        t = i / sample_rate
        sample = 0.0
        
        # Экспоненциальное затухание звука струны (piano decay)
        envelope = math.exp(-1.8 * t)
        
        for f in freqs:
            # Основной тон + гармоники для чистого акустического тембра рояля
            note = (
                0.60 * math.sin(2 * math.pi * f * t) +       # Основной тон
                0.25 * math.sin(2 * math.pi * f * 2 * t) +   # 1-я гармоника
                0.10 * math.sin(2 * math.pi * f * 3 * t) +   # 2-я гармоника
                0.05 * math.sin(2 * math.pi * f * 4 * t)     # 3-я гармоника
            )
            sample += note
            
        sample = sample / len(freqs) * envelope * 0.8
        
        # Клиппинг
        sample = max(-1.0, min(1.0, sample))
        
        # 16-bit PCM
        pcm_val = int(sample * 32767)
        audio_data.append(pcm_val)
        
    with wave.open(out_path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        packed_data = bytearray()
        for sample in audio_data:
            packed_data.extend(struct.pack('<h', sample))
        wf.writeframes(packed_data)
        
    print(f"✅ Файл создан: {out_path} ({os.path.getsize(out_path)} байт)")

if __name__ == "__main__":
    gen_piano_chord()
