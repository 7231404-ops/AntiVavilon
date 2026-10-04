#!/usr/bin/env python3
import os
import time
import json
import random
import urllib.request
import asyncio
import subprocess
from datetime import datetime, timedelta, timezone
import edge_tts

MEDIA_DIR = "/data/data/com.termux/files/home/AntiVavilon/media"
STAGING_FILE = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_STAGING.mp3")
TARGET_FILE = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_CURRENT.mp3")
RAW_VOICE = os.path.join(MEDIA_DIR, "00_RAW_VOICE_TEMP.mp3")

# Единый часовой пояс Казахстана / Костанай (UTC+5)
TZ_KOSTANAY = timezone(timedelta(hours=5))
VOICES = ["ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural"]

os.makedirs(MEDIA_DIR, exist_ok=True)

def get_kostanay_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=53.2198&longitude=63.6354&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto"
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
    now = datetime.now(TZ_KOSTANAY)
    time_phrase = format_ru_time(now.hour, now.minute)
    temp = get_kostanay_weather()
    temp_phrase = format_ru_temp(temp)

    greetings = ["Доброе утро", "Здравствуйте", "В эфире Радио Тюбетейка"]
    if 5 <= now.hour < 12: greetings = ["Доброе утро", "С добрым утром, Костанай"]
    elif 12 <= now.hour < 18: greetings = ["Добрый день", "Хорошего дня, Костанай"]
    elif 18 <= now.hour < 23: greetings = ["Добрый вечер", "Уютного вечера"]
    else: greetings = ["Доброй ночи", "Ночной эфир Радио Тюбетейка"]

    greet = random.choice(greetings)
    weather_part = f", за окном {temp_phrase}" if temp_phrase else ""
    text = f"{greet}! В Костанае {time_phrase}{weather_part}. Оставайтесь на волне Тюбетейки."

    voice = random.choice(VOICES)
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(RAW_VOICE)
    except Exception as e:
        print("[TTS Error]:", e)
        return False

    if not os.path.isfile(RAW_VOICE) or os.path.getsize(RAW_VOICE) < 10000:
        return False

    # Пре-рендер подложки (Pre-rendered Ducking): голос + тихая фоновая музыка
    bed_candidates = [
        os.path.join(MEDIA_DIR, "music", "track_steppe_ambient_1.mp3"),
        os.path.join(MEDIA_DIR, "music", "covers", "cover_piano_chill_2.mp3"),
        os.path.join(MEDIA_DIR, "music", "beat_chill_2.mp3")
    ]
    bed_track = None
    for cand in bed_candidates:
        if os.path.isfile(cand):
            bed_track = cand
            break

    if bed_track:
        # Микшируем голос поверх музыки с плавным фейдаутом подложки
        cmd = [
            "ffmpeg", "-y", "-threads", "1", "-i", RAW_VOICE, "-t", "25", "-i", bed_track,
            "-filter_complex",
            "[1:a]volume=0.18[bg]; [0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[out]",
            "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "128k", STAGING_FILE
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0 or not os.path.isfile(STAGING_FILE):
            os.replace(RAW_VOICE, STAGING_FILE)
    else:
        os.replace(RAW_VOICE, STAGING_FILE)

    if os.path.isfile(RAW_VOICE):
        try: os.remove(RAW_VOICE)
        except: pass

    # Атомарная замена файла маяка
    if os.path.isfile(STAGING_FILE) and os.path.getsize(STAGING_FILE) > 10000:
        os.replace(STAGING_FILE, TARGET_FILE)
        print(f"[{datetime.now(TZ_KOSTANAY).strftime('%H:%M:%S')}] Маяк с подложкой успешно обновлен: {text}")
        return True
    return False

async def loop_runner():
    while True:
        try:
            await prepare_and_verify_beacon()
        except Exception as e:
            print("[Scheduler Exception]:", e)
        # Каждые 6 минут проверяем и обновляем маяк
        await asyncio.sleep(360)

if __name__ == "__main__":
    asyncio.run(loop_runner())
