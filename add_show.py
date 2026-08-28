#!/usr/bin/env python3
import sys
import os
import subprocess

sys.path.append(os.path.expanduser('~/AntiVavilon'))

try:
    from safe_tts import make_show
except ImportError:
    print("❌ Ошибка: не найден safe_tts.py в ~/AntiVavilon!")
    sys.exit(1)

if len(sys.argv) < 3:
    print("⚠️ Использование: add-show <имя_файла.mp3> \"Текст передачи\"")
    sys.exit(1)

filename = sys.argv[1]
if not filename.endswith('.mp3'):
    filename += '.mp3'

text = " ".join(sys.argv[2:])

# 1. Создаем безопасный файл
make_show(filename, text)

# 2. Автоматически запускаем ОТК
print("🔄 Запуск проверки ОТК...")
subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)
