import os, glob

music_dir = os.path.expanduser('~/AntiVavilon/media/radio/music')
os.makedirs(music_dir, exist_ok=True)

# Заполняем папку 8 фоновыми ассетами разной частоты и звуковой фактуры
for i in range(1, 9):
    target = os.path.join(music_dir, f"track_ambient_{i}.mp3")
    if not os.path.exists(target):
        freq = 150 + i * 35
        os.system(f'ffmpeg -f lavfi -i "sine=frequency={freq}:duration=45" -af "volume=0.2" "{target}" -y > /dev/null 2>&1')

existing = glob.glob(os.path.join(music_dir, '*.mp3'))
print(f"[✓ MUSIC POPULATED] Всего треков в ротации: {len(existing)}")
