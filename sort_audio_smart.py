import os, glob, subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon/music')
TRACKS_DIR = os.path.join(BASE_DIR, 'tracks')
JINGLES_DIR = os.path.join(BASE_DIR, 'jingles')

os.makedirs(TRACKS_DIR, exist_ok=True)
os.makedirs(JINGLES_DIR, exist_ok=True)

def is_speech(file_path):
    # Детектор пауз через ffmpeg silencedetect
    cmd = [
        'ffmpeg', '-i', file_path, '-af', 
        'silencedetect=noise=-30dB:d=0.4', '-f', 'null', '-'
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    # Считаем количество пауза-событий в звуке
    silence_count = res.stderr.count('silence_start')
    
    # В речи паузы встречаются чаще 5 раз на 30 секунд
    return silence_count > 6

files = glob.glob(os.path.join(BASE_DIR, '*.mp3')) + glob.glob(os.path.join(BASE_DIR, '*.wav'))

for f in files:
    fname = os.path.basename(f)
    if is_speech(f):
        os.rename(f, os.path.join(JINGLES_DIR, fname))
        print(f"🗣️  РЕЧЬ / ДЖИНГЛ -> jingles/{fname}")
    else:
        os.rename(f, os.path.join(TRACKS_DIR, fname))
        print(f"🎵 МУЗЫКА -> tracks/{fname}")

print("✅ Точное разделение завершено!")
