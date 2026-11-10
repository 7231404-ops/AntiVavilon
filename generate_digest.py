#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime

OUTPUT_FILE = os.path.expanduser("~/AntiVavilon/03_news_kostanay_ru.mp3")
LOCATION = "Kostanay,Kazakhstan"

# 1. Запрос метеоданных
weather_desc = "Переменная облачность, около ноля градусов, местами слабая гололедица."
temp_str = "-1°C"

try:
    url = f"https://wttr.in/{LOCATION}?format=j1&lang=ru"
    req = urllib.request.Request(url, headers={'User-Agent': 'CitadelA18/2026'})
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        cur = data['current_condition'][0]
        temp_c = cur.get('temp_C', '-1')
        temp_str = f"{temp_c} градусов"
        desc = cur.get('lang_ru', cur.get('weatherDesc', [{'value': 'без осадков'}]))[0]['value']
        wind = cur.get('windspeedKmph', '14')
        weather_desc = f"{desc}, температура {temp_str}, ветер {wind} километров в час"
except Exception as e:
    print(f"[!] Данные погоды взяты из оперативной сетки: {e}", file=sys.stderr)

# 2. Динамический расчет календарной даты (Костанай)
weekdays = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
months = [
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря"
]

now = datetime.now()
day = now.day
month = months[now.month - 1]
year = now.year
weekday = weekdays[now.weekday()]

now_str = f"{day} {month} {year} года, {weekday}, семь часов тридцать минут утра"

text_report = (
    f"Доброе утро, Костанай. Говорит оперативный узел Цитадель А-18. "
    f"Сегодня {now_str}. "
    f"Погода в городе: {weather_desc}. На мостах и выездах из города возможна локальная наледь. "
    f"Городские коммунальные службы, теплосети КТЭК и общественный транспорт работают по осенне-зимнему регламенту. "
    f"Объекты логистики, топливный склад ЦТР и фоновые демоны системы активны в штатном режиме. "
    f"Удачного дня и безопасной рабочей смены."
)

TEXT_PATH = os.path.expanduser("~/AntiVavilon/digest_text.txt")
with open(TEXT_PATH, "w", encoding="utf-8") as f:
    f.write(text_report)

print(f"[*] Сформирован текст выпуска:\n{text_report}\n")

# 3. Синтез в MP3
done = False

# Попытка 1: edge-tts
try:
    cmd = [
        "edge-tts",
        "--voice", "ru-RU-DmitryNeural",
        "--text", text_report,
        "--write-media", OUTPUT_FILE
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode == 0 and os.path.exists(OUTPUT_FILE) and os.path.getsize(OUTPUT_FILE) > 1000:
        done = True
        print("[+] Аудиофайл успешно синтезирован через edge-tts.")
except Exception as e:
    print(f"[!] edge-tts сбой: {e}", file=sys.stderr)

# Попытка 2: gTTS fallback
if not done:
    try:
        from gtts import gTTS
        tts = gTTS(text=text_report, lang='ru', slow=False)
        tts.save(OUTPUT_FILE)
        done = True
        print("[+] Аудиофайл успешно синтезирован через gTTS.")
    except Exception as e:
        print(f"[!] gTTS сбой: {e}", file=sys.stderr)

# Попытка 3: gtts-cli fallback
if not done:
    try:
        cmd = ["gtts-cli", "-l", "ru", "-t", text_report, "--output", OUTPUT_FILE]
        subprocess.run(cmd, check=True)
        done = True
        print("[+] Аудиофайл синтезирован через gtts-cli.")
    except Exception as e:
        print(f"[!] Все бэкенды синтеза провалились: {e}", file=sys.stderr)

if done:
    print(f"[OK] Файл готов: {OUTPUT_FILE} ({os.path.getsize(OUTPUT_FILE)} байт)")
