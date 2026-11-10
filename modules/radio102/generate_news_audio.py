import os
import sys
import subprocess
from pathlib import Path

NEWS_TEXT = (
    "Доброе утро, Костанай! В эфире сводка погоды и городских новостей на вторник, 27 октября 2026 года. "
    "О погоде: утро в областном центре ясное, температура воздуха около минус одного градуса, ощущается как минус четыре. "
    "Днём ожидается солнечная погода, воздух прогреется до плюс двенадцати градусов Цельсия, без осадков. Ветер северо-западный, умеренный. "
    "К новостям региона: в Костанае начал работу крупный производственный кластер «Кондитерская столица» с инвестициями в двадцать миллиардов тенге. "
    "Городские службы напоминают: сегодня с 10:00 до 18:00 в связи с плановыми ремонтами электросетей пройдут временные отключения в отдельных районах частного сектора. "
    "Желаем успешного и продуктивного дня! Оставайтесь на волне Radio102."
)

PLAYLIST_DIR = Path("/data/data/com.termux/files/home/AntiVavilon/data/radio102/playlist")
PLAYLIST_DIR.mkdir(parents=True, exist_ok=True)
RAW_AUDIO = PLAYLIST_DIR / "raw_news_temp.mp3"
TARGET_FILE = PLAYLIST_DIR / "03_news_kostanay_ru.mp3"

def synthesize():
    # Попытка 1: edge-tts с женским голосом Svetlana (часто не попадает под троттлинг)
    print("[1/3] Попытка синтеза через edge-tts (ru-RU-SvetlanaNeural)...")
    res = subprocess.run([
        "edge-tts",
        "--voice", "ru-RU-SvetlanaNeural",
        "--text", NEWS_TEXT,
        "--write-media", str(RAW_AUDIO)
    ], capture_output=True, text=True)
    
    if res.returncode == 0 and RAW_AUDIO.exists() and RAW_AUDIO.stat().st_size > 1000:
        return True
        
    print("edge-tts временно недоступен или заблокирован сервером. Переключаемся на резервный Google TTS...")
    
    # Попытка 2: gTTS (Google Translate TTS API) — 100% стабильность сохранения в mp3
    try:
        from gtts import gTTS
    except ImportError:
        print("Установка легковесного резервного модуля gTTS...")
        subprocess.run([sys.executable, "-m", "pip", "install", "gtts"], check=True)
        from gtts import gTTS
        
    tts = gTTS(text=NEWS_TEXT, lang='ru', slow=False)
    tts.save(str(RAW_AUDIO))
    return RAW_AUDIO.exists() and RAW_AUDIO.stat().st_size > 1000

if not synthesize():
    print("Ошибка: не удалось сгенерировать сырой аудиофайл.")
    sys.exit(1)

print("[2/3] Мастеринг и нормализация звука под эфир Radio102 (loudnorm, 128k, 44100Hz)...")

duration_result = subprocess.run(
    [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(RAW_AUDIO)
    ],
    capture_output=True,
    text=True,
    check=True
)

duration = float(duration_result.stdout.strip())
fade_duration = min(1.2, duration / 4)
fade_start = max(0.0, duration - fade_duration)

audio_filter = (
    "loudnorm=I=-18:LRA=7:tp=-2,"
    "afade=t=in:ss=0:d=0.5,"
    f"afade=t=out:st={fade_start:.3f}:d={fade_duration:.3f}"
)

cmd_ffmpeg = [
    "ffmpeg", "-y",
    "-i", str(RAW_AUDIO),
    "-af", audio_filter,
    "-codec:a", "libmp3lame",
    "-b:a", "128k",
    "-ar", "44100",
    "-ac", "2",
    str(TARGET_FILE)
]
subprocess.run(cmd_ffmpeg, check=True)

if RAW_AUDIO.exists():
    RAW_AUDIO.unlink()

print(f"[3/3] Файл успешно обновлен: {TARGET_FILE}")
