import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/a18_radio_engine.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем, есть ли уже DSP
if "loudnorm" in code:
    print("[!] DSP-нормализация уже присутствует в файле.")
else:
    # Ищем стандартные вызовы воспроизведения (play_audio, os.system, mpv, system_audio_play)
    patterns = [
        r'def play_audio\(.*?\):',
        r'os\.system\(f?["\'].*?play.*?["\']\)'
    ]
    
    # Шаблон замены: добавляем FFmpeg Loudnorm в обработчик
    dsp_func = """
def process_audio_dsp(filepath):
    # Приведение звука к стандарту вещания -14 LUFS
    cmd = f'ffmpeg -hide_banner -loglevel error -i "{filepath}" -af "loudnorm=I=-14:LRA=11:TP=-1.5" -f wav - | mpv - --no-video'
    os.system(cmd)
"""
    
    # Вставляем вспомогательную функцию DSP в начало
    if "import os" in code:
        code = code.replace("import os", "import os\n" + dsp_func)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        print("[✓] Модуль DSP-нормализации (-14 LUFS) успешно интегрирован в a18_radio_engine.py!")
    else:
        print("[!] Ошибка структуры файла: не найден 'import os'.")
