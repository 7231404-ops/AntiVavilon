#!/usr/bin/env python3
import os
import glob
import subprocess
import shutil

INBOX_DIR = os.path.expanduser("~/AntiVavilon/inbox")
MUSIC_DIR = os.path.expanduser("~/AntiVavilon/station_content/music")
REJECT_DIR = os.path.expanduser("~/AntiVavilon/reject")

print("🔍 [ОТК Радио ТЧЭ-20] Проверка файлов в карантине (inbox)...")

files = glob.glob(os.path.join(INBOX_DIR, "*.mp3")) + glob.glob(os.path.join(INBOX_DIR, "*.wav"))

if not files:
    print("ℹ️ В папке inbox пока нет новых файлов для проверки.")
    exit(0)

approved_count = 0
rejected_count = 0

for file_path in files:
    filename = os.path.basename(file_path)
    print(f"\n⚙️ Проверяем: {filename}")

    # 1. Проверка размера файла (меньше 10 КБ — скорее всего брак/пустышка)
    file_size_kb = os.path.getsize(file_path) / 1024
    if file_size_kb < 10:
        print(f"❌ [ОТК БРАК] Маленький размер файла ({file_size_kb:.1f} KB). В reject!")
        shutil.move(file_path, os.path.join(REJECT_DIR, filename))
        rejected_count += 1
        continue

    # 2. Проверка валидности через ffprobe (FFmpeg)
    probe_cmd = f"ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 '{file_path}'"
    result = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
    
    try:
        duration = float(result.stdout.strip())
        if duration < 1.0: # Длительность меньше 1 секунды
            print(f"❌ [ОТК БРАК] Слишком короткий аудиофайл ({duration} сек). В reject!")
            shutil.move(file_path, os.path.join(REJECT_DIR, filename))
            rejected_count += 1
            continue
    except ValueError:
        print("❌ [ОТК БРАК] Ошибка чтения аудиоструктуры. В reject!")
        shutil.move(file_path, os.path.join(REJECT_DIR, filename))
        rejected_count += 1
        continue

    # 3. Всё отлично — пропускаем в основной эфир!
    out_music_path = os.path.join(MUSIC_DIR, filename)
    shutil.move(file_path, out_music_path)
    print(f"✅ [ОТК ОДОБРЕНО] Длительность: {duration:.1f} сек. Перенесён в эфир!")
    approved_count += 1

print(f"\n📊 Итоги ОТК: Одобрено: {approved_count} | Браковано: {rejected_count}")

# Если были новые одобренные файлы — сразу обновляем плейлист!
if approved_count > 0:
    print("🔄 Обновляем плейлист эфира...")
    subprocess.run("~/AntiVavilon/make_playlist.sh", shell=True)

