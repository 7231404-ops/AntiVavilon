import os

file_path = os.path.expanduser('~/AntiVavilon/a18_radio_engine.py')

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    # Заменяем получение списка файлов на прямой рекурсивный поиск
    if "music_files =" in line:
        new_lines.append("    music_files = [os.path.join(dp, f) for dp, dn, filenames in os.walk(os.path.expanduser('~/AntiVavilon/media/radio/music')) for f in filenames if f.endswith('.mp3')]\n")
    else:
        new_lines.append(line)

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("[✓ DIRECT PATCH] Поиск файлов переведен на прямой os.walk.")
