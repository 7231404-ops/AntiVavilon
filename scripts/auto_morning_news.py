#!/usr/bin/env python3
import os, sys, time, json, urllib.parse, urllib.request, subprocess
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
AUDIO_DIR = BASE / "content" / "audio"
NEWS_DIR = BASE / "content" / "news"
TEMP_DIR = BASE / "media_pipeline" / "temp" / "news"
SCRIPTS_DIR = BASE / "scripts"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)
NEWS_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

OUT_FILE = AUDIO_DIR / "03_news_kostanay_ru.mp3"
NEWS_LINK = NEWS_DIR / "03_news_kostanay_ru.mp3"

WEEKDAYS_RU = ["понедельник", "вторник", "среду", "четверг", "пятницу", "субботу", "воскресенье"]
MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]

def get_kostanay_weather():
    """Получение прогноза Open-Meteo для Костаная без API ключей"""
    lat, lon = 53.2144, 63.6246
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&daily=temperature_2m_max,temperature_2m_min&timezone=Asia%2FAlmaty"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'AntiVavilon/1.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            curr = data.get("current_weather", {})
            temp_curr = round(curr.get("temperature", 0))
            wind = round(curr.get("windspeed", 5))
            daily = data.get("daily", {})
            t_max = round(daily.get("temperature_2m_max", [10])[0])
            t_min = round(daily.get("temperature_2m_min", [0])[0])
            return temp_curr, t_max, t_min, wind
    except Exception as e:
        print(f"[!] Ошибка погоды: {e}, fallback")
        return 0, 10, -2, 4

def generate_text():
    now = datetime.now()
    day_name = WEEKDAYS_RU[now.weekday()]
    month_name = MONTHS_RU[now.month - 1]
    day_num = now.day
    
    t_curr, t_max, t_min, wind = get_kostanay_weather()
    
    sign_curr = "плюс" if t_curr > 0 else ("минус" if t_curr < 0 else "")
    curr_str = f"{sign_curr} {abs(t_curr)}" if sign_curr else "ноль"
    
    text = (
        f"В эфире утренний информационный выпуск и прогноз погоды для жителей Костаная на {day_name}, {day_num}-е {month_name}. "
        f"О погоде в областном центре: в утренние часы температура воздуха составляет около {curr_str} градусов, "
        f"ветер умеренный, около {wind} метров в секунду. В дневные часы воздух прогреется до плюс {t_max} градусов, "
        f"существенных осадков синоптики не прогнозируют. "
        f"К новостям региона: коммунальные службы Костаная продолжают плановую работу по обеспечению бесперебойного теплоснабжения жилых массивов. "
        f"На городских маршрутах пассажирского транспорта обеспечивается регулярный график движения. "
        f"В эфире городская волна Радио-102. Продуктивного дня и отличного настроения!"
    )
    return text

def split_text(text, max_len=90):
    words = text.split()
    chunks, curr = [], []
    for w in words:
        if sum(len(x) + 1 for x in curr) + len(w) <= max_len:
            curr.append(w)
        else:
            if curr: chunks.append(" ".join(curr))
            curr = [w]
    if curr: chunks.append(" ".join(curr))
    return chunks

def download_chunk(text, out_path):
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={urllib.parse.quote(text)}&tl=ru&client=tw-ob"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as resp:
        out_path.write_bytes(resp.read())

def synthesize_and_build():
    text = generate_text()
    print(f"[*] Сформирован текст сводки:\n{text}\n")
    
    chunks = split_text(text)
    parts = []
    for i, ch in enumerate(chunks, 1):
        f = TEMP_DIR / f"chunk_{i:02d}.mp3"
        download_chunk(ch, f)
        parts.append(f)
        time.sleep(0.2)
        
    list_txt = TEMP_DIR / "concat_news.txt"
    with open(list_txt, "w", encoding="utf-8") as lf:
        for p in parts:
            lf.write(f"file '{p}'\n")
            
    cmd = (
        f'nice -n 15 ffmpeg -y -nostats -threads 1 -f concat -safe 0 -i "{list_txt}" '
        f'-af "aresample=async=1000,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 2 -b:a 128k "{OUT_FILE}" -loglevel error'
    )
    os.system(cmd)
    
    list_txt.unlink(missing_ok=True)
    for p in parts:
        p.unlink(missing_ok=True)
        
    if NEWS_LINK.exists() or NEWS_LINK.is_symlink():
        NEWS_LINK.unlink()
    NEWS_LINK.symlink_to(OUT_FILE)
    print(f"[✓] Файл сводки обновлен: {OUT_FILE}")

    # Пересборка эфирного часа
    print("[*] Пересборка радио-часа...")
    subprocess.run(["python3", str(SCRIPTS_DIR / "build_radio_hour.py")], check=True)
    
    # Запуск анализатора и отправка отчёта
    print("[*] Анализ и отправка отчета...")
    subprocess.run(["python3", str(SCRIPTS_DIR / "radio_analyzer.py")], check=True)

if __name__ == "__main__":
    synthesize_and_build()
