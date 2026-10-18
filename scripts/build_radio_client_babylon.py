#!/usr/bin/env python3
import os
import sys
import subprocess
import datetime
import urllib.request
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_MP3 = BASE_DIR / "content" / "audio" / "03_radio_client_ru.mp3"
RADIO_MP3 = BASE_DIR / "content" / "radio" / "03_radio_client_ru.mp3"
TEMP_WAV = BASE_DIR / "content" / "audio" / "temp_radio.wav"

OUTPUT_MP3.parent.mkdir(parents=True, exist_ok=True)
RADIO_MP3.parent.mkdir(parents=True, exist_ok=True)

# 1. Погода Костанай
temp_c = "+5"
try:
    req = urllib.request.Request("https://wttr.in/Kostanay?format=j1", headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode())
        temp_c = data["current_condition"][0]["temp_C"]
        if not str(temp_c).startswith("-") and not str(temp_c).startswith("+"):
            temp_c = f"+{temp_c}"
except Exception:
    pass

# 2. Базовый текст
text_client = (
    f"Костанай на связи. За бортом {temp_c} градусов. "
    "Финансовый радар Вавилона: глобальные корпорации встраивают нейросети прямо в клавиатуры и документы, "
    "чтобы контролировать каждое набранное слово и каждую транзакцию. Внешний мир переходит на платную регистрацию каждого шага. "
    "Хранить ресурсы в чужих базах данных — значит добровольно отдавать контроль над своей жизнью. "
    "Контур Анти-Вавилон держит автономный рубеж: физический расчет, закрытые P2P-сделки и нулевой след в системе. "
    "Казна узла обеспечена. Если нужен чистый расчет, обмен без блокировок или суверенная защита — связывайся с диспетчером. "
    "Не держи лишнего в системе. Выходи в реальность."
)

# 3. Слот 12:00/18:00 — теперь с FORCE_HOUR для теста
current_hour = int(os.getenv("FORCE_HOUR", str(datetime.datetime.now().hour)))
if current_hour in [12, 18]:
    text_client += (
        " Внимание контура. Разбор полевой воронки. "
        "Женская аудитория сейчас в ядре Вавилона: синдром я все тяну сама. "
        "Гиперконтроль в семье работает как гиперконтроль в сокетах — вызывает глухую блокировку системы. "
        "Чем сильнее давишь на узел-партнер, тем глубже он уходит в пассивность. "
        "Вавилон учит нас воевать за правоту внутри тыла, вместо укрепления тыла. "
        "Сила контура начинается там где возвращаешь право на паузу. "
        "Когда тыл суверенен, внешний шторм бессилен."
    )

print(f"[*] Час={current_hour} | Текст: {text_client[:120]}...", flush=True)

# 4. Синтез
generated = False
try:
    from gtts import gTTS
    tts = gTTS(text=text_client, lang='ru', slow=False)
    tts.save(str(OUTPUT_MP3))
    generated = True
    print("[+] gTTS", flush=True)
except Exception as e:
    try:
        subprocess.run(f'espeak -v ru "{text_client}" -w "{TEMP_WAV}"', shell=True, check=True)
        subprocess.run(f'ffmpeg -y -i "{TEMP_WAV}" -b:a 128k "{OUTPUT_MP3}"', shell=True, check=True)
        if os.path.exists(TEMP_WAV):
            os.remove(TEMP_WAV)
        generated = True
        print("[+] espeak/ffmpeg", flush=True)
    except Exception as err:
        print(f"[!] Сбой: {err}", flush=True)

if generated and OUTPUT_MP3.exists():
    RADIO_MP3.unlink(missing_ok=True)
    RADIO_MP3.symlink_to(OUTPUT_MP3)
    print(f"[✓] Боевой: {OUTPUT_MP3} ({OUTPUT_MP3.stat().st_size} байт) -> {RADIO_MP3}", flush=True)
