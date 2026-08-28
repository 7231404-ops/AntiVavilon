import os
import time
from datetime import datetime

print("🎵 Улучшенный Lo-fi Генератор A18")

MUSIC_DIR = "music"
os.makedirs(MUSIC_DIR, exist_ok=True)

def generate_atmospheric_track():
    timestamp = datetime.now().strftime("%H%M")
    filename = f"night_kostanay_{timestamp}.mp3"
    filepath = os.path.join(MUSIC_DIR, filename)
    
    print(f"🎧 Генерирую атмосферный трек: {filename}")
    
    # Более сложный звук: бас + шум + мелодия
    cmd = f'ffmpeg -y -f lavfi -i "sine=frequency=110:duration=45" ' \
          f'-f lavfi -i "sine=frequency=440:duration=45" ' \
          f'-f lavfi -i "anoisesrc=c=pink:duration=45" ' \
          f'-filter_complex "[0:a]volume=0.6[a1];[1:a]volume=0.3,highpass=f=200[a2];[2:a]volume=0.4,lowpass=f=4000[a3];[a1][a2][a3]amix=inputs=3:duration=first,atempo=0.96" ' \
          f'-ar 44100 -b:a 128k "{filepath}"'
    
    os.system(cmd)
    print(f"✅ Сохранено: {filepath}")
    return filepath

if __name__ == "__main__":
    for i in range(2):
        generate_atmospheric_track()
        time.sleep(2)
    
    print("\n🎵 Готово! Теперь попробуй в боте")
