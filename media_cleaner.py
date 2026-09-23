import os
import time

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
PLAYLIST_PATH = os.path.join(RADIO_DIR, "playlist.m3u")
MAX_AGE_SECONDS = 86400  # 24 часа

def clean_old_media():
    now = time.time()
    removed_files = set()

    if not os.path.exists(RADIO_DIR):
        return

    for filename in os.listdir(RADIO_DIR):
        if filename.startswith("news_live_") or filename.startswith("ad_custom_"):
            filepath = os.path.join(RADIO_DIR, filename)
            file_age = now - os.path.getmtime(filepath)
            
            if file_age > MAX_AGE_SECONDS:
                try:
                    os.remove(filepath)
                    removed_files.add(f"./{filename}")
                    print(f"🗑️ Удален устаревший файл: {filename}")
                except Exception as e:
                    print(f"⚠️ Ошибка удаления {filename}: {e}")

    if removed_files and os.path.exists(PLAYLIST_PATH):
        with open(PLAYLIST_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
        with open(PLAYLIST_PATH, "w", encoding="utf-8") as f:
            for line in lines:
                if line.strip() not in removed_files:
                    f.write(line)

if __name__ == '__main__':
    clean_old_media()
