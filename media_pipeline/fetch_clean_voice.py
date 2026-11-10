#!/usr/bin/env python3
import os, urllib.request, urllib.parse, subprocess

TEMP_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline/temp")
os.makedirs(TEMP_DIR, exist_ok=True)
raw_out = os.path.join(TEMP_DIR, "tts_download.mp3")
clean_out = os.path.join(TEMP_DIR, "pro_male_voice.wav")

text = "Автосканер Лаунч Икс 431. Оригинал, в наличии в Костанае. Цена шестьдесят пять тысяч тенге. Доставка и самовывоз. Заказывайте сейчас!"
encoded_text = urllib.parse.quote(text)

# Используем открытый шлюз Google Translate TTS напрямую с высоким качеством потока
url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded_text}&tl=ru&client=tw-ob"

req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"
})

print("[*] Загрузка аудиопотока...")
with urllib.request.urlopen(req, timeout=15) as resp:
    with open(raw_out, "wb") as f:
        f.write(resp.read())

print("[+] Поток получен. Применяем модуляцию тембра и эквализацию...")

# Преобразуем тембр: понижаем питч до мужского баритона, ускоряем до живой речи и накладываем компрессор
cmd = [
    "ffmpeg", "-y", "-i", raw_out,
    "-af", "asetrate=24000*0.82,atempo=1.45,highpass=f=90,equalizer=f=300:width_type=h:width=120:g=4,equalizer=f=3200:width_type=h:width=1000:g=3,acompressor=threshold=0.12:ratio=4:attack=5:release=50,volume=2.2",
    clean_out
]
subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
print(f"[+] Чистый голос готов: {clean_out}")
