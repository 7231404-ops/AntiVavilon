#!/usr/bin/env python3
import json
import os
import sys
import urllib.request
from datetime import datetime
from gtts import gTTS

TARGET = os.path.expanduser("~/AntiVavilon/03_news_kostanay_ru.mp3")
LOG_FILE = os.path.expanduser("~/AntiVavilon/memory/ephemeral/events.log")
ENV_FILE = os.path.expanduser("~/AntiVavilon/.env")

def load_env():
    env = {}
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def log_event(status, details):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    ts = datetime.now().isoformat()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {status}: {details}\n")

def get_kostanay_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        "latitude=53.2144&longitude=63.6246&current=temperature_2m,apparent_temperature,wind_speed_10m&timezone=auto"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilonNode/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        cur = data.get("current", {})
        temp = round(cur.get("temperature_2m", 0))
        app_temp = round(cur.get("apparent_temperature", temp))
        wind = round(cur.get("wind_speed_10m", 0) / 3.6, 1)
        return f"температура {temp}°C (ощущается как {app_temp}°C), ветер {wind} м/с."

def send_telegram_audio(token, chat_id, file_path, caption):
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    url = f"https://api.telegram.org/bot{token}/sendAudio"

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="audio"; filename="{os.path.basename(file_path)}"\r\n'
        f"Content-Type: audio/mpeg\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(url, data=body)
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.status == 200

if len(sys.argv) > 1:
    text = " ".join(sys.argv[1:])
else:
    try:
        weather_str = get_kostanay_weather()
    except Exception as err:
        weather_str = "данные уточняются, на дорогах возможна гололедица."
        log_event("WARNING", f"Сбой API погоды: {err}")

    text = (
        f"Доброе утро, Костанай. Сводка узла Анти Вавилон. "
        f"Погода: {weather_str} "
        f"Городские службы работают в штатном режиме. "
        f"Мониторинг активен."
    )

print(f"[*] Генерация аудио в {TARGET}...")
try:
    tts = gTTS(text=text, lang='ru', slow=False)
    tts.save(TARGET)
    log_event("SUCCESS", f"Сгенерирован {os.path.basename(TARGET)}, {len(text)} симв.")
    print("[+] Аудио сгенерировано.")
except Exception as e:
    log_event("ERROR", f"Сбой генерации TTS: {str(e)}")
    print(f"[-] Ошибка TTS: {e}")
    sys.exit(1)

# Отправка в Telegram
env = load_env()
token = env.get("TELEGRAM_TOKEN")
chat_id = env.get("TELEGRAM_CHAT_ID")

if token and chat_id:
    try:
        print("[*] Передача аудио в Telegram...")
        caption = f"🎙 Утренний эфир (Костанай)\n{text}"
        if send_telegram_audio(token, chat_id, TARGET, caption):
            log_event("TELEGRAM_OK", f"Выпуск отправлен в чат {chat_id}")
            print("[+] Аудио успешно доставлено в Telegram.")
    except Exception as e:
        log_event("TELEGRAM_FAIL", f"Сбой отправки: {str(e)}")
        print(f"[-] Ошибка Telegram: {e}")
else:
    print("[i] TELEGRAM_CHAT_ID не задан в .env, пропуск отправки.")
