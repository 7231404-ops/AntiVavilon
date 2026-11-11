#!/bin/bash
set -e

# Целевой каталог, откуда скрипт видео берет звук
OUT_DIR="$HOME/AntiVavilon/audio"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/03_news_kostanay_ru.mp3"

WORK_DIR="${TMPDIR:-$PREFIX/tmp}/news_tts_$$"
mkdir -p "$WORK_DIR"
export WORK_DIR

python3 - << 'PYEOF'
import urllib.request, urllib.parse, os, re

# Сводка на среду, 11 ноября 2026 года
text = (
    "Доброе утро, Костанай. "
    "В эфире сводка новостей и погоды A18 Systems на одиннадцатое ноября. "
    "В городе облачно, температура воздуха около нуля градусов, ночью заморозки до минус трех. "
    "Ветер юго-западный, умеренный, четыре метра в секунду. "
    "На загородных трассах и выездах из города сохраняются очаги гололедицы. "
    "Движение по проспекту Абая и улице Баймагамбетова штатное. "
    "Топливные узлы станции Костанай и ТЧЭ-20 работают в штатном режиме снабжения. "
    "Всем продуктивного рабочего дня и безаварийных маршрутов."
)

work_dir = os.environ.get("WORK_DIR")
sentences = re.split(r'(?<=[.!?]) +', text)
file_list_path = os.path.join(work_dir, "concat_list.txt")

parts = []
headers = {'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36'}

for idx, sentence in enumerate(sentences):
    s = sentence.strip()
    if not s:
        continue
    part_path = os.path.join(work_dir, f"part_{idx:02d}.mp3")
    url = 'https://translate.google.com/translate_tts?ie=UTF-8&tl=ru&client=tw-ob&q=' + urllib.parse.quote(s)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp, open(part_path, 'wb') as f:
        f.write(resp.read())
    parts.append(f"file '{part_path}'\n")

with open(file_list_path, 'w') as f:
    f.writelines(parts)
PYEOF

echo "[1/2] Сшивание аудиофрагментов через ffmpeg..."
ffmpeg -y -f concat -safe 0 -i "$WORK_DIR/concat_list.txt" -ar 44100 -ac 2 -b:a 192k "$OUT_FILE" -loglevel error

# Синхронизируем и в ~/AntiVavilon/data/audio/
mkdir -p "$HOME/AntiVavilon/data/audio"
cp "$OUT_FILE" "$HOME/AntiVavilon/data/audio/03_news_kostanay_ru.mp3"

rm -rf "$WORK_DIR"
cp "$OUT_FILE" /sdcard/Download/03_news_kostanay_ru.mp3 2>/dev/null || true

ls -lh "$OUT_FILE"
echo "[+] Файл 03_news_kostanay_ru.mp3 успешно обновлен актуальной сводкой от 11 ноября!"
