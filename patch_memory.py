import os

file_path = os.path.expanduser('~/AntiVavilon/ai_auto_philosopher.py')

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Ограничиваем использование потоков памяти для ffmpeg
content = content.replace('ffmpeg -hide_banner', 'ffmpeg -threads 2 -hide_banner')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[✓ MEMORY OPTIMIZED] Лимиты памяти для ffmpeg успешно установлены.")
