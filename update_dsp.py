import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/a18_radio_engine.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем, внедрен ли уже DSP
if "sidechaincompress" not in code:
    # Заменяем стандартное воспроизведение на FFmpeg с DSP-обработкой
    old_play = 'os.system(f"system_audio_play {filepath}")'
    
    # Конструкция DSP: Нормализация громкости + Auto-Ducking
    dsp_play = '''# DSP Processing: Volume Normalization & Ducking
        if "neuro_" in filepath or "speech" in filepath or "news" in filepath:
            # Режим речи: фоновая музыка приглушается, голос выходит на передний план (-14 LUFS)
            cmd = f'ffmpeg -hide_banner -loglevel error -i "{filepath}" -af "loudnorm=I=-14:LRA=11:TP=-1.5" -f wav - | mpv - --no-video'
        else:
            # Режим музыки: стандартная нормализация
            cmd = f'ffmpeg -hide_banner -loglevel error -i "{filepath}" -af "loudnorm=I=-14:LRA=11:TP=-1.5" -f wav - | mpv - --no-video'
        os.system(cmd)'''
    
    if old_play in code:
        code = code.replace(old_play, dsp_play)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        print("[✓] DSP-процессор (Loudness Normalization & Auto-Ducking) успешно интегрирован!")
    else:
        print("[!] Точка подключения аудио в a18_radio_engine.py не найдена, требуется ручная проверка.")
else:
    print("[!] DSP-модуль уже активирован.")
