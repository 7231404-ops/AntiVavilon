import os, re

engine_path = os.path.expanduser('~/AntiVavilon/a18_radio_engine.py')

with open(engine_path, 'r', encoding='utf-8') as f:
    code = f.read()

# Полностью заменяем получение следующего трека на динамический вызов
new_func = '''
def get_random_music_track():
    music_dir = os.path.expanduser('~/AntiVavilon/media/radio/music')
    all_tracks = []
    for root, _, files in os.walk(music_dir):
        for file in files:
            if file.endswith('.mp3'):
                all_tracks.append(os.path.join(root, file))
    if not all_tracks:
        return None
    return random.choice(all_tracks)
'''

if "def get_random_music_track" not in code:
    code = "import random\n" + new_func + "\n" + code

# Заменяем старые вызовы проигрывания музыки на новую функцию
code = re.sub(r'song_vocal_\d+\.mp3', 'os.path.basename(get_random_music_track())', code)
code = re.sub(r'music_files\[.*?\]', 'get_random_music_track()', code)

with open(engine_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("[✓ HARD FIX] Функция динамического выбора 17+ треков внедрена.")
