import math
import struct
import wave
import os

OUTPUT_FILE = os.path.expanduser("~/AntiVavilon/media/radio102_stream_432hz.wav")
SAMPLE_RATE = 44100
DURATION = 30
BASE_FREQ = 432.0

def generate_warm_pad():
    num_samples = int(SAMPLE_RATE * DURATION)
    
    with wave.open(OUTPUT_FILE, 'w') as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        
        frames = bytearray()
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            
            # Низкая тепличная гармоника (Суб-бас 108 Гц = 432 / 4)
            sub = 0.4 * math.sin(2 * math.pi * (BASE_FREQ / 4) * t)
            
            # Основной тон 432 Гц (мягкий)
            mid = 0.3 * math.sin(2 * math.pi * BASE_FREQ * t)
            
            # Золотой квинтовый интервал (648 Гц) для гармонии
            fifth = 0.15 * math.sin(2 * math.pi * (BASE_FREQ * 1.5) * t)
            
            # Медленная LFO-модуляция ("дыхание" звука раз в 6 секунд)
            lfo = 0.5 + 0.5 * math.sin(2 * math.pi * 0.166 * t)
            
            # Итоговый микс с мягкой амплитудой
            val = (sub + mid + fifth) * (0.6 + 0.4 * lfo)
            
            # Fade in / Fade out
            fade = 1.0
            if i < SAMPLE_RATE * 3:
                fade = i / (SAMPLE_RATE * 3)
            elif i > num_samples - SAMPLE_RATE * 3:
                fade = (num_samples - i) / (SAMPLE_RATE * 3)
                
            sample_int = int(max(min(val * fade * 32767 * 0.5, 32767), -32768))
            frames.extend(struct.pack('<hh', sample_int, sample_int))
            
        wav.writeframes(frames)
    print("✅ Сгенерирован мягкий музыкальный Ambient 432 Гц")

if __name__ == "__main__":
    generate_warm_pad()
