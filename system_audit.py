import os, glob, subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
MEDIA_DIR = os.path.join(BASE_DIR, 'media')

print("🔍 --- НАЧАЛО КОМПЛЕКСНОГО АУДИТА A18.SYSTEMS ---")

# 1. Зачистка хлама в памяти
os.system("pkill -9 -f mpv 2>/dev/null")
os.system("pkill -9 -f real_radio_player 2>/dev/null")
os.system("rm -f /tmp/mpvsocket ~/AntiVavilon/data/*.lock ~/AntiVavilon/data/*.sock 2>/dev/null")
print("✅ 1. Память и зависшие сокеты очищены.")

# 2. Аудит аудиофайлов
tracks = []
for root, _, files in os.walk(MEDIA_DIR):
    for f in files:
        if f.lower().endswith(('.mp3', '.wav', '.ogg', '.m4a')):
            tracks.append(os.path.join(root, f))

print(f"✅ 2. Найдено медиа-файлов: {len(tracks)} шт.")

# 3. Ревизия устаревших скриптов-дубликатов
dup_files = ['radio_daemon.py', 'radio_daemon_safe.py', 'fix_radio_light.py', 'upgrade_smart_rotation.py']
removed = 0
for df in dup_files:
    path = os.path.join(BASE_DIR, df)
    if os.path.exists(path):
        os.remove(path)
        removed += 1
print(f"✅ 3. Удалено устаревших скриптов-дубликатов: {removed} шт.")

print("🚀 --- АУДИТ ЗАВЕРШЕН. ГОТОВНОСТЬ К ПЕРЕЗАПУСКУ СИСТЕМЫ ---")
