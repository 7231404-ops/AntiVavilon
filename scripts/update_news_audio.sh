#!/bin/bash
set -e

OUT_DIR="$HOME/AntiVavilon/data/audio"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/03_news_kostanay_ru.mp3"
WORK_DIR="${TMPDIR:-$PREFIX/tmp}/news_tts_$$"
mkdir -p "$WORK_DIR"

python3 - << 'PYEOF'
import urllib.request, urllib.parse, os, subprocess, re

text = (
    "Доброе утро, Костанай. "
    "В эфире сводка новостей и погоды A18 Systems на девятнадцатое октября. "
    "В городе переменная облачность, температура воздуха от одного до трех градусов тепла утром, днем прогрев до восьми градусов. "
    "Ветер юго-западный, умеренный, четыре-семь метров в секунду. "
    "Дорожная обстановка стабильная, на выездах на Рудный и по проспекту Абая движение в рабочем ритме. "
    "Коммунальные службы поддерживают штатный гидравлический режим теплосетей, элеваторы области завершают приемку зерна осеннего сбора. "
    "Всем продуктивного дня и безаварийных маршрутов."
)

work_dir = os.environ.get("WORK_DIR", "/data/data/com.termux/files/usr/tmp")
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

echo "[2/2] Очистка и дублирование в общую память..."
rm -rf "$WORK_DIR"
cp "$OUT_FILE" /sdcard/Download/03_news_kostanay_ru.mp3 2>/dev/null || true

ls -lh "$OUT_FILE"
echo "Файл 03_news_kostanay_ru.mp3 успешно обновлен!"
