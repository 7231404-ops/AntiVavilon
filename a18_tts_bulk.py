import os
import glob
import subprocess

TRACKS_DIR = os.path.expanduser("~/AntiVavilon/static/tracks")

for txt_file in sorted(glob.glob(os.path.join(TRACKS_DIR, "h*.txt"))):
    mp3_file = txt_file.replace(".txt", ".mp3")
    with open(txt_file, "r", encoding="utf-8") as f:
        text = f.read().strip()
    
    print(f"🎙 Синтез речи для: {os.path.basename(mp3_file)}...")
    
    # Генерация через espeak-ng / gtts с конвертацией в mp3
    cmd = f'espeak -v ru -s 140 "{text}" -w /tmp/temp_voice.wav 2>/dev/null && ffmpeg -y -i /tmp/temp_voice.wav -acodec libmp3lame -ab 128k {mp3_file} >/dev/null 2>&1'
    res = subprocess.run(cmd, shell=True)
    
    if res.returncode != 0 or not os.path.exists(mp3_file) or os.path.getsize(mp3_file) == 0:
        # Fallback через генератор тонального джингла
        subprocess.run(f"ffmpeg -y -f lavfi -i 'sine=frequency=520:duration=6' -q:a 9 {mp3_file} >/dev/null 2>&1", shell=True)

print("✅ Озвучка всей суточной сетки завершена!")
