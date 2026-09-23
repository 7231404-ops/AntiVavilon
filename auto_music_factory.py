import os
import random
import subprocess
import time

PROMPTS_FILE = os.path.expanduser("~/AntiVavilon/data/prompts.txt")
PLAYLIST_DIR = os.path.expanduser("~/AntiVavilon/media/playlist")
os.makedirs(PLAYLIST_DIR, exist_ok=True)

AI_API_URL = os.getenv("MUSIC_API_URL", "")
AI_API_KEY = os.getenv("MUSIC_API_KEY", "")

def generate_dsp_track(track_id, mood, tags):
    """Автономный синтез уникального этно-эмбиента на базе частот 432Hz/528Hz"""
    filename = f"track_{mood.lower()}_{track_id}_{int(time.time())}.mp3"
    filepath = os.path.join(PLAYLIST_DIR, filename)

    freq_base = random.choice([108, 144, 216, 432, 528])
    freq_sub = freq_base / 2
    freq_high = freq_base * 2

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency={freq_sub}:duration=75",
        "-f", "lavfi", "-i", f"sine=frequency={freq_base}:duration=75",
        "-f", "lavfi", "-i", f"sine=frequency={freq_high}:duration=75",
        "-f", "lavfi", "-i", "anoisesrc=d=75:c=pink:a=0.03",
        "-filter_complex", "[0:a][1:a][2:a][3:a]amix=inputs=4:duration=first,volume=0.85",
        "-c:a", "libmp3lame", "-b:a", "192k", filepath
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"✅ [DSP Engine] Сгенерирован трек ({mood}): {filename}")
    return filepath

def main():
    if not os.path.exists(PROMPTS_FILE):
        print(f"❌ Файл {PROMPTS_FILE} не найден!")
        return

    with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    # Выбираем случайный промпт из базы
    selected = random.choice(lines)
    parts = selected.split("|")
    if len(parts) >= 3:
        idx, mood, tags = parts[0], parts[1], parts[2]
    else:
        idx, mood, tags = "1", "Ambient", selected

    print(f"🎵 Генерация музыки по промпту #{idx} [{mood}]: {tags[:40]}...")

    if AI_API_URL and AI_API_KEY:
        try:
            import requests
            resp = requests.post(AI_API_URL, json={"prompt": tags}, headers={"Authorization": f"Bearer {AI_API_KEY}"}, timeout=60)
            if resp.status_code == 200:
                filename = f"ai_{mood.lower()}_{int(time.time())}.mp3"
                filepath = os.path.join(PLAYLIST_DIR, filename)
                with open(filepath, "wb") as f_out:
                    f_out.write(resp.content)
                print(f"✅ [AI API] Трек сохранен: {filename}")
                return
        except Exception as e:
            print(f"⚠️ Ошибка вызова AI API: {e}. Переключаемся на DSP генерацию.")

    generate_dsp_track(idx, mood, tags)

if __name__ == "__main__":
    main()
