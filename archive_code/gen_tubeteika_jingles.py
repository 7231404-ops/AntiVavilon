#!/usr/bin/env python3
from gtts import gTTS
import gtts.lang
import os

jingles = {
    "ru": ("ru", "Вы слушаете Радио Тюбетейка! Душевный эфир, отличная музыка и родные мотивы."),
    "kk": ("kk", "Сіз Түбетейка радиосын тыңдап отырсыз! Көңілді әндер мен жүрекке жылы әуендер!"),
    "en": ("en", "You are listening to Radio Tubeteika! Warm vibes and original sound.")
}

# Получаем словарь всех поддерживаемых gTTS языков
supported_langs = gtts.lang.tts_langs()

for lang_code, (gtts_lang, text) in jingles.items():
    folder = os.path.expanduser(f"~/AntiVavilon/station_content/{lang_code}/jingles")
    os.makedirs(folder, exist_ok=True)
    out_file = os.path.join(folder, "intro.mp3")

    # Если gTTS не знает 'kk' в текущем API, подставляем безопасный язык 'ru'
    target_lang = gtts_lang if gtts_lang in supported_langs else "ru"

    try:
        tts = gTTS(text=text, lang=target_lang)
        tts.save(out_file)
        print(f"✅ Фирменный джингл Радио Тюбетейка [{lang_code.upper()}] готов!")
    except Exception as e:
        print(f"⚠️ Ошибка при генерации [{lang_code.upper()}]: {e}")

