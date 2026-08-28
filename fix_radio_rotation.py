import os, re

engine_path = os.path.expanduser('~/AntiVavilon/a18_radio_engine.py')

with open(engine_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Вшиваем честный random shuffle для музыкальных треков вместо кругового цикла
if "import random" not in content:
    content = "import random\n" + content

# Меняем выборку треков на случайную
old_pattern = r'music_files\[.*\]'
new_pattern = 'random.choice(music_files)'

content = re.sub(old_pattern, new_pattern, content)

with open(engine_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[✓ ROTATION FIXED] Перемешивание треков (Random Shuffle) активировано.")
