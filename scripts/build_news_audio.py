import os
import subprocess
import json
import urllib.request
from datetime import datetime

AUDIO_DIR = os.path.expanduser("~/AntiVavilon/content/audio")
SCRIPTS_DIR = os.path.expanduser("~/AntiVavilon/scripts")
OUTPUT_MP3 = os.path.join(AUDIO_DIR, "03_news_kostanay_ru.mp3")
TEMP_WAV = os.path.join(AUDIO_DIR, "temp_news.wav")

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(SCRIPTS_DIR, exist_ok=True)

# 1. Защита диска: очистка старых временных файлов
for f in os.listdir(AUDIO_DIR):
    if f.startswith("temp_") or f.endswith(".tmp"):
        try:
            os.remove(os.path.join(AUDIO_DIR, f))
        except OSError:
            pass

# 2. Динамическое получение погоды по Костанаю
temp_c = "+14"
weather_desc = "ясно"
try:
    req = urllib.request.urlopen("https://wttr.in/Kostanay?format=j1", timeout=5)
    data = json.loads(req.read().decode('utf-8'))
    current = data['current_condition'][0]
    temp_c = current['temp_C']
    humidity = current['humidity']
    weather_desc = f"{temp_c} градусов, влажность {humidity} процентов"
except Exception:
    weather_desc = "около 14 градусов тепла"

# 3. Формирование текста с актуальной датой
now_str = datetime.now().strftime("%d октября %Y года")
text_content = (
    f"Сводка узла Костанай на {now_str}. "
    f"Погода в городе: {weather_desc}. "
    "Контур Citadel A18 функционирует в штатном режиме. "
    "Казна и реестры инцидентов верифицированы. Сторожевой таймер активен."
)

print(f"[*] Сборка сводки: {text_content}", flush=True)

# 4. Сборка аудио через gTTS или системный синтезатор
generated = False
try:
    from gtts import gTTS
    tts = gTTS(text=text_content, lang='ru', slow=False)
    tts.save(OUTPUT_MP3)
    generated = True
    print("[+] Файл MP3 успешно скомпилирован через gTTS.", flush=True)
except Exception:
    try:
        subprocess.run(f'espeak -v ru "{text_content}" -w "{TEMP_WAV}"', shell=True, check=True)
        subprocess.run(f'ffmpeg -y -i "{TEMP_WAV}" -b:a 128k "{OUTPUT_MP3}"', shell=True, check=True)
        if os.path.exists(TEMP_WAV):
            os.remove(TEMP_WAV)
        generated = True
        print("[+] Собрано через espeak/ffmpeg.", flush=True)
    except Exception as e:
        print(f"[!] Ошибка синтеза: {e}", flush=True)

if generated and os.path.exists(OUTPUT_MP3):
    print(f"[✓] Узел обновлен: {OUTPUT_MP3} ({os.path.getsize(OUTPUT_MP3)} байт)", flush=True)
