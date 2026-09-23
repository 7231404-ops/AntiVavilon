import os
import glob
import subprocess

TOKEN = "***REMOVED_A18_OLD_1***" # Будет прочитан автоматически
BASE_DIR = os.path.expanduser('~/AntiVavilon')

# Извлекаем токен
with open(os.path.join(BASE_DIR, 'a18_admin_bot.py'), 'r', encoding='utf-8') as f:
    import re
    m = re.search(r'([0-9]{8,11}:[a-zA-Z0-9_-]{30,40})', f.read())
    if m:
        TOKEN = m.group(1)

# Получаем последний трек
tracks = sorted(glob.glob(os.path.join(BASE_DIR, 'media/playlist/*.mp3')), key=os.path.getmtime, reverse=True)
if not tracks:
    print("❌ Нет MP3 треков!")
    exit(1)

track_path = tracks[0]
print(f"🎵 Отправка файла: {track_path}")

# Попробуем отправить админу
ADMIN_ID = "5621438363"

cmd = [
    "curl", "-v", "-X", "POST",
    f"https://api.telegram.org/bot{TOKEN}/sendAudio",
    "-F", f"chat_id={ADMIN_ID}",
    "-F", f"audio=@{track_path}",
    "-F", "caption=📻 Радио Тюбитейка / Радио-102 | Эфирный релиз"
]

subprocess.run(cmd)
