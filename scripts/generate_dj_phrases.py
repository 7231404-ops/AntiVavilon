#!/usr/bin/env python3
from gtts import gTTS
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DJ_DIR = BASE / "content" / "jingles" / "dj"
DJ_DIR.mkdir(parents=True, exist_ok=True)

phrases = {
    "dj_01_continue.mp3":       "Продолжаем эфир на Радио-102.",
    "dj_02_more_music.mp3":     "Не переключайтесь, впереди ещё больше музыки.",
    "dj_03_wave.mp3":           "Вы на волне Радио-102, город Костанай.",
    "dj_04_news_time.mp3":      "А теперь — оперативные новости и погода.",
    "dj_05_ad_break.mp3":       "А сейчас — короткая рекламная пауза.",
    "dj_06_back_after_ad.mp3":  "Возвращаемся в эфир. Продолжаем!",
    "dj_07_stay_tuned.mp3":     "Оставайтесь с нами, будет интересно.",
    "dj_08_good_mood.mp3":      "Хорошего настроения и приятного дня!",
    "dj_09_music_nonstop.mp3":  "Музыка нон-стоп на Радио-102.",
    "dj_10_next_track.mp3":     "А теперь — следующий трек.",
    "dj_11_time_check.mp3":     "Проверим время. Точное время в эфире.",
    "dj_12_listen_online.mp3":  "Слушайте Радио-102 онлайн, двадцать четыре часа в сутки.",
    "dj_13_weather_short.mp3":  "Коротко о погоде.",
    "dj_14_thanks.mp3":         "Спасибо, что вы с нами.",
    "dj_15_goodbye.mp3":        "До встречи в следующем часе. Оставайтесь на Радио-102!",
}

for filename, text in phrases.items():
    out = DJ_DIR / filename
    tts = gTTS(text=text, lang='ru', slow=False)
    tts.save(str(out))
    print(f"[+] {filename}: {text}")

print(f"\n[✓] Готово! {len(phrases)} DJ-фраз в {DJ_DIR}")
