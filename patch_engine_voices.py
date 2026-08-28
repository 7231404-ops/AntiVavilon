import os
import shutil

def check_and_play_user_voices():
    voices_dir = os.path.expanduser("~/AntiVavilon/media/radio/user_voices")
    archive_dir = os.path.join(voices_dir, "archive")
    os.makedirs(archive_dir, exist_ok=True)
    
    if os.path.exists(voices_dir):
        files = sorted([f for f in os.listdir(voices_dir) if f.endswith('.mp3')])
        if files:
            target_file = os.path.join(voices_dir, files[0])
            print(f"[🎙 ENGINE] Эфирная врезка: {files[0]}")
            
            # Воспроизведение через mpv напрямую
            os.system(f'mpv --no-video --really-quiet --af="loudnorm=I=-14:TP=-1.5" "{target_file}"')
                
            shutil.move(target_file, os.path.join(archive_dir, files[0]))
