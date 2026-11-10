#!/usr/bin/env python3
from gtts import gTTS
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
JINGLES_DIR = BASE / "content" / "jingles"
JINGLES_DIR.mkdir(parents=True, exist_ok=True)

jingles = {
    "station_id.mp3":    "Радио-102, Костанай! Вы в эфире.",
    "news_intro.mp3":    "А теперь — оперативные новости и погода.",
    "ad_intro.mp3":      "Реклама на Радио-102.",
    "time_signal.mp3":   "Точное время.",
    "promo.mp3":         "Слушайте Радио-102 онлайн, двадцать четыре часа в сутки.",
    "outro.mp3":         "Спасибо, что были с нами. Радио-102!",
    "weather_intro.mp3": "Погода в Костанае.",
}

for filename, text in jingles.items():
    out = JINGLES_DIR / filename
    tts = gTTS(text=text, lang='ru', slow=False)
    tts.save(str(out))
    print(f"[+] {filename}: {text}")

print(f"\n[✓] Готово! Джинглы в {JINGLES_DIR}")
