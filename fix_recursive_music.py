import os, re

engine_path = os.path.expanduser('~/AntiVavilon/a18_radio_engine.py')

with open(engine_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Вшиваем рекурсивный поиск всех .mp3 во всех подпапках music/
old_glob = r"glob\.glob\(.*music.*\)"
new_glob = "glob.glob(os.path.expanduser('~/AntiVavilon/media/radio/music/**/*.mp3'), recursive=True)"

if "recursive=True" not in content:
    content = re.sub(old_glob, new_glob, content)
    with open(engine_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("[✓ SUCCESS] Включен рекурсивный охват всех музыкальных папок.")
