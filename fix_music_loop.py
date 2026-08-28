import os, glob

engine_path = os.path.expanduser('~/AntiVavilon/a18_radio_engine.py')

with open(engine_path, 'r', encoding='utf-8') as f:
    code = f.read()

# Жесткий patch: считываем файлы прямо в месте вызова
code = code.replace(
    "all_tracks = []",
    "all_tracks = glob.glob(os.path.expanduser('~/AntiVavilon/media/radio/music/**/*.mp3'), recursive=True)"
)

with open(engine_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("[✓ FIX APPLIED] Ротация перезавязана на полный рекурсивный поиск mp3.")
