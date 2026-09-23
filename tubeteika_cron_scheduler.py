#!/usr/bin/env python3
import os
import time
import json
import random
import urllib.request
import asyncio
from datetime import datetime, timedelta
import edge_tts

MEDIA_DIR = "/data/data/com.termux/files/home/AntiVavilon/media"
STAGING_FILE = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_STAGING.mp3")
TARGET_FILE = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_CURRENT.mp3")

os.makedirs(MEDIA_DIR, exist_ok=True)

def get_kostanay_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=53.2198&longitude=63.6354&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=Asia%2FQyzylorda"
        req = urllib.request.Request(url, headers={'User-Agent': 'TubeteikaRadio/2.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return round(data['current']['temperature_2m'])
    except Exception as e:
        print("[Weather API error]:", e)
        return None

def format_ru_time(h, m):
    if h in [1, 21]: h_str = f"{h} час"
    elif h in [2, 3, 4, 22, 23]: h_str = f"{h} часа"
    else: h_str = f"{h} часов"

    if m == 0: return f"{h_str} ровно"
    if m % 10 == 1 and m != 11: m_str = f"{m} минута"
    elif m % 10 in [2, 3, 4] and m not in [12, 13, 14]: m_str = f"{m} минуты"
    else: m_str = f"{m:02d} минут"
    return f"{h_str} {m_str}"

def format_ru_temp(t):
    if t is None: return ""
    sign = "плюс" if t > 0 else ("минус" if t < 0 else "")
    val = abs(t)
    if val % 10 == 1 and val != 11: deg = "градус"
    elif val % 10 in [2, 3, 4] and val not in [12, 13, 14]: deg = "градуса"
    else: deg = "градусов"
    return f"{sign} {val} {deg}"

async def prepare_and_verify_beacon():
    # Прогнозируем время с упреждением в 2 минуты
    target_time = datetime.now() + timedelta(minutes=2)
    h, m = target_time.hour, target_time.minute
    
    time_phrase = format_ru_time(h, m)
    temp = get_kostanay_weather()
    weather_phrase = f"В Костанае {format_ru_temp(temp)}." if temp is not None else ""

    phrases = [
        ("ru-RU-DmitryNeural", f"Салам, Костанай! Радио Тюбитейка на связи. На часах около {time_phrase}. {weather_phrase} Слушаем отличную музыку и держим отличный настрой!"),
        ("ru-RU-SvetlanaNeural", f"Привет, любимый город! В эфире Радио Тюбитейка. Время — {time_phrase}. {weather_phrase} Желаем вам прекрасного дня и легких дорог!"),
        ("kk-KZ-DauletNeural", f"Қайырлы күн, Қостанай! Толқында Төбетейка радиосы. Сағат {h} болды. Күндеріңіз керемет өтсін!")
    ]

    voice, text = random.choice(phrases)

    # 1. Генерация в теневой файл (Staging)
    comm = edge_tts.Communicate(text, voice, rate="+5%", pitch="+1Hz")
    await comm.save(STAGING_FILE)

    # 2. Проверка валидности (Sanity Check)
    if not os.path.exists(STAGING_FILE):
        print("[ERROR] Файл предгенерации не создался.")
        return False

    size = os.path.getsize(STAGING_FILE)
    if size < 25000:  # Меньше 25 КБ — подозрение на битый файл
        print(f"[REJECT] Файл забракован по размеру: {size} байт.")
        return False

    # 3. Атомарная подмена файла (Atomic Swap) — без блокировки чтения оркестратором
    os.replace(STAGING_FILE, TARGET_FILE)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [VERIFIED OK] Подготовлена и верифицирована отбивка на {h}:{m:02d} | Погода: {temp}°C | Голос: {voice}")
    return True

async def loop_runner():
    while True:
        try:
            await prepare_and_verify_beacon()
        except Exception as e:
            print("[Scheduler Exception]:", e)
        # Каждые 8 минут обновляем и предзагружаем свежий блок
        await asyncio.sleep(480)

if __name__ == "__main__":
    asyncio.run(loop_runner())
