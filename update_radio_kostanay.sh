#!/data/data/com.termux/files/usr/bin/bash
set -e

DIR="$HOME/AntiVavilon"
cd "$DIR"
mkdir -p audio logs "$PREFIX/tmp"

PY_SCRIPT="$PREFIX/tmp/gen_news.py"

cat << 'PYEOF' > "$PY_SCRIPT"
import os
import subprocess, shutil
from datetime import datetime

today = datetime.now().strftime("%d октября %Y года")

news_text = (
    f"Доброе утро, Костанай. В эфире оперативная сводка радиостанции Тюбетейка на {today}. "
    "Погодные условия в регионе: штормовое предупреждение Казгидромета, вторжение арктических воздушных масс. "
    "В Костанае ожидаются осадки в виде снега с дождем, температура днем около плюс трех, ночью около нуля, "
    "ветер юго-западный с порывами до двадцати миль в час, на дорогах местами гололедица. "
    "Городские события: коммунальные службы продолжают наладку гидравлических параметров отопления в жилом фонде. "
    "Полиция опровергла ночные фейковые сообщения в соцсетях, учебные заведения и объекты города работают штатно. "
    "Железнодорожный узел Костанай и депо ТЧ-20 несут дежурство в усиленном режиме безопасности. "
    "Всем продуктивного дня и чистого радиоэфира в контуре АнтиВавилон."
)

wav_path = "audio/03_news_kostanay_ru.wav"
mp3_path = "audio/03_news_kostanay_ru.mp3"

generated = False

# 1. Piper TTS
if os.path.exists(os.path.expanduser("~/.local/bin/piper")) or bool(shutil.which("piper")):
    cmd = f'echo "{news_text}" | piper --model ru_RU-dmitri-medium --output_file {wav_path} && ffmpeg -y -i {wav_path} -b:a 128k {mp3_path}'
    if subprocess.run(cmd, shell=True).returncode == 0:
        generated = True

# 2. Fallback: gTTS
if not generated:
    try:
        from gtts import gTTS
        tts = gTTS(text=news_text, lang='ru')
        tts.save(mp3_path)
        generated = True
    except Exception:
        pass

# 3. Fallback: espeak-ng
if not generated:
    subprocess.run(f'espeak-ng -v ru -w {wav_path} "{news_text}" 2>/dev/null && ffmpeg -y -i {wav_path} {mp3_path} 2>/dev/null', shell=True)

if os.path.exists(mp3_path):
    print("AUDIO_OK")
else:
    print("AUDIO_FAIL")
PYEOF

python3 "$PY_SCRIPT" >> "$DIR/logs/news_update.log" 2>&1
rm -f "$PY_SCRIPT"
    cp -f "$DIR/audio/03_news_kostanay_ru.mp3" "$DIR/media/00_LIVE_BEACON_CURRENT.mp3"

# Перезапуск / подхват радио
sv restart tubeteika-8088 2>/dev/null || true
echo "[$(date)] Обновление сводки завершено успешно." >> "$DIR/logs/news_update.log"
