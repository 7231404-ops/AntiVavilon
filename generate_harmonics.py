import math
import struct
import wave
import os

OUTPUT_DIR = os.path.expanduser("~/AntiVavilon/media")
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "radio102_stream_432hz.wav")

SAMPLE_RATE = 44100
DURATION = 30  # секунд
BASE_FREQ = 432.0
BINAURAL_BEAT = 4.32  # Тета-ритм
PHI = (1 + math.sqrt(5)) / 2  # Золотое сечение (1.618033...)

def generate_wave():
    num_samples = int(SAMPLE_RATE * DURATION)

    with wave.open(OUTPUT_FILE, 'w') as wav:
        wav.setnchannels(2)  # Стерео
        wav.setsampwidth(2)  # 16-bit PCM
        wav.setframerate(SAMPLE_RATE)

        frames = bytearray()
        for i in range(num_samples):
            t = i / SAMPLE_RATE

            # Левый канал: 432 Гц + обертон по Phi
            left_val = (
                0.7 * math.sin(2 * math.pi * BASE_FREQ * t) +
                0.3 * math.sin(2 * math.pi * (BASE_FREQ * PHI) * t)
            )

            # Правый канал: 432 + 4.32 Гц (Бинауральный резонанс) + обертон
            right_val = (
                0.7 * math.sin(2 * math.pi * (BASE_FREQ + BINAURAL_BEAT) * t) +
                0.3 * math.sin(2 * math.pi * (BASE_FREQ * PHI) * t)
            )

            # Огибающая (плавное нарастание и затухание по 2 сек)
            fade = 1.0
            if i < SAMPLE_RATE * 2:
                fade = i / (SAMPLE_RATE * 2)
            elif i > num_samples - SAMPLE_RATE * 2:
                fade = (num_samples - i) / (SAMPLE_RATE * 2)

            left_int = int(max(min(left_val * fade * 32767 * 0.8, 32767), -32768))
            right_int = int(max(min(right_val * fade * 32767 * 0.8, 32767), -32768))

            frames.extend(struct.pack('<hh', left_int, right_int))

        wav.writeframes(frames)

    sz_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
    print(f"✅ Мастер-трек 432 Гц сгенерирован: {OUTPUT_FILE} ({sz_mb:.2f} MB)")

if __name__ == "__main__":
    generate_wave()
