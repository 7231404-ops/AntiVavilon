#!/usr/bin/env python3
from gtts import gTTS
import gtts.lang
import os

# Канонические тексты джинглов
jingles = {
    "ru": ("ru", "Вы слушаете Радио AntiVavilon! Лучшая музыка и авторский эфир."),
    "kk": ("kk", "Сіз AntiVavilon радиосын тыңдап отырсыз! Тек сапалы музыка мен авторлық эфир."),
    "en": ("en", "You are listening to AntiVavilon Radio! Pure vibe and custom sounds.")
}

# Получаем список поддерживаемых языков gTTS
supported_langs = gtts.lang.tts_langs()

for lang_code, (gtts_lang, text) in jingles.items():
    folder = os.path.expanduser(f"~/AntiVavilon/station_content/{lang_code}/jingles")
    os.makedirs(folder, exist_ok=True)
    out_file = os.path.join(folder, "intro.mp3")
    
    # Проверяем код языка
    target_lang = gtts_lang if gtts_lang in supported_langs else "ru"
    
    try:
        tts = gTTS(text=text, lang=target_lang)
        tts.save(out_file)
        print(f"✅ Джингл [{lang_code.upper()}] успешно сгенерирован: {out_file}")
    except Exception as e:
        print(f"⚠️ Ошибка при создании [{lang_code.upper()}]: {e}")

