#!/usr/bin/env python3
import os
import sys
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_MP3 = BASE_DIR / "content" / "audio" / "03_news_kostanay_ru.mp3"
RADIO_MP3 = BASE_DIR / "content" / "radio" / "03_news_kostanay_ru.mp3"
TEMP_WAV = BASE_DIR / "content" / "audio" / "temp_news.wav"

OUTPUT_MP3.parent.mkdir(parents=True, exist_ok=True)
RADIO_MP3.parent.mkdir(parents=True, exist_ok=True)

# Сводка новостей и погоды Костаная на 18 октября
news_text = (
    "Доброе утро, Костанай. На связи диспетчерский узел Цитадель А18. "
    "Воскресенье, восемнадцатое октября. Сводка погоды: на термометрах плюс 4 градуса, по ощущениям плюс два, солнечно. "
    "В течение дня воздух прогреется до плюс двадцати градусов при западном ветре до пяти миль в час. "
    "Главные события за сутки. "
    "Первое: футбольный клуб Тобол одержал яркую победу над столичным Женисом со счетом 4:2, набрав сорок очков в Премьер-лиге. "
    "Второе: костанайские параатлеты во главе с Игорем Худяковым начали выступления в Японии в преддверии летних Азиатских Пара игр. "
    "Третье: пожарные расчеты и крестьянские хозяйства ликвидировали возгорание сухой травы на открытой территории за городской чертой, угрозы жилым массивам нет. "
    "Четвертое: в новом сосновом экопарке на сорока четырех гектарах продолжается обустройство прогулочных зон и транспортной логистики. "
    "Узел держит ритм. Берегите тыл, держите ресурсы под личным контролем и оставайтесь в реальности."
)

print(f"[*] Синтез сводки новостей Костаная ({len(news_text)} симв.)...", flush=True)

generated = False

# 1. Сборка через gTTS
try:
    from gtts import gTTS
    tts = gTTS(text=news_text, lang='ru', slow=False)
    tts.save(str(OUTPUT_MP3))
    generated = True
    print("[+] Сводка новостей скомпилирована через gTTS.", flush=True)
except Exception as e:
    print(f"[!] Сбой gTTS ({e}), запуск резервного espeak/ffmpeg...", flush=True)
    try:
        subprocess.run(f'espeak -v ru "{news_text}" -w "{TEMP_WAV}"', shell=True, check=True)
        subprocess.run(f'ffmpeg -y -i "{TEMP_WAV}" -b:a 128k "{OUTPUT_MP3}"', shell=True, check=True)
        if TEMP_WAV.exists():
            TEMP_WAV.unlink()
        generated = True
        print("[+] Скомпилировано через espeak/ffmpeg.", flush=True)
    except Exception as err:
        print(f"[!] Критический сбой синтеза: {err}", flush=True)

# 2. Обновление симлинка для эфирного плеера
if generated and OUTPUT_MP3.exists():
    if RADIO_MP3.is_symlink() or RADIO_MP3.exists():
        RADIO_MP3.unlink(missing_ok=True)
    RADIO_MP3.symlink_to(OUTPUT_MP3)
    print(f"[✓] Боевой файл обновлен: {OUTPUT_MP3} ({OUTPUT_MP3.stat().st_size} байт)", flush=True)
    print(f"[✓] Симлинк радио активен: {RADIO_MP3} -> {RADIO_MP3.resolve()}", flush=True)
