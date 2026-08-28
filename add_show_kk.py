#!/usr/bin/env python3
from gtts import gTTS
import sys
import os
import subprocess

if len(sys.argv) < 3:
    print("⚠️ Использование: add-show-kk <имя_файла.mp3> \"Текст на казахском\"")
    sys.exit(1)

filename = sys.argv[1]
if not filename.endswith('.mp3'):
    filename += '.mp3'

text = " ".join(sys.argv[2:])

inbox_path = os.path.expanduser(f"~/AntiVavilon/inbox/{filename}")

# Озвучка на казахском языке (lang='kk')
tts = gTTS(text=text, lang='kk')
tts.save(inbox_path)
print(f"📥 [InBox Қазақша] Ролик записан: {filename}")

# Запуск ОТК
subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)
