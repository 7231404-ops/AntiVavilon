#!/usr/bin/env python3
import os, urllib.request, urllib.parse, subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

out_voice = os.path.join(TEMP_DIR, "pro_male_voice.mp3")

# Фонетически подготовленный текст с естественными паузами
text = "Автосканер Лаунч Икс 431. Оригинал, в наличии в Костанае! Цена — 65 тысяч тенге. Есть быстрая доставка и самовывоз. Заказывайте прямо сейчас!"

# Пробуем открытый шлюз естественного синтеза речи с мужским голосом
url = "https://tts.api.cloud.yandex.net/speech/v1/tts:synthesize"
headers = {"User-Agent": "Mozilla/5.0"}

# Если демо-запрос недоступен, генерируем мужской тон через питч-шифтер FFmpeg из Google TTS
raw_mp3 = os.path.join(TEMP_DIR, "gtts_temp.mp3")
from gtts import gTTS
tts = gTTS(text=text, lang="ru")
tts.save(raw_mp3)

# Преобразуем женский роботизированный голос в плотный мужской баритон (понижение тона на 3 полутона + темп 1.18x + компрессор)
cmd = [
    "ffmpeg", "-y", "-i", raw_mp3,
    "-af", "asetrate=24000*0.84,atempo=1.40,highpass=f=80,equalizer=f=250:width_type=h:width=100:g=4,equalizer=f=3200:width_type=h:width=1200:g=2,acompressor=threshold=0.12:ratio=4:attack=5:release=50,volume=1.9",
    out_voice
]
subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
print(f"[+] Мужской диктор сформирован: {out_voice}")

# Сводим ролик заново с гитарой
subprocess.run(["python3", os.path.join(BASE_DIR, "build_clean_promo.py")], check=True)
subprocess.run(["python3", os.path.expanduser("~/AntiVavilon/scripts/push_commercial_tg.py")], check=True)
