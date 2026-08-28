#!/usr/bin/env python3
from gtts import gTTS
import os
import subprocess

# Расширенный словарь замены (Профессиональные + Обычные слова и ударения)
DICTIONARY_FIXES = {
    # Железнодорожное
    "машинистов": "маш-и-нИс-тов",
    "машинистам": "маш-и-нИс-там",
    "машинисты": "маш-и-нИс-ты",
    "помощников": "помОщ-ни-ков",
    "ТЧЭ-20": "Тэ-Че-Э двАдцать",
    "Костанай": "КостанАй",
    "Тобол": "ТобОл",
    "Кушмурун": "КушмурУн",

    # Обычные разговорные слова и частые ошибки gTTS
    "здравствуйте": "здрАв-ствуй-те",
    "потому что": "по-тому-что",
    "сегодня": "сегОдня",
    "вообще": "во-общЕ",
    "короче": "корОче...",
    "конечно": "конЕчно",
    "понял": "пОня-л",
    "понравилось": "понрАви-лось",
    "ребята": "ребЯта",
    "друзья": "друзьЯ",
    "хорошо": "хорошО",
    "отлично": "отлИч-но",
    "будет": "бУдет",
    "стоило": "стОи-ло",
    "стоит": "стО-ит",
    "быстро": "бЫс-тро"
}

def apply_speech_rhythm(text):
    """Добавляет естественный ритм, паузы и ударения в обычные предложения"""
    # Заменяем опасные слова
    for bad_word, good_word in DICTIONARY_FIXES.items():
        text = text.replace(bad_word, good_word)
    
    # Добавляем паузные знаки на запятых и знаках препинания для живого дыхания
    text = text.replace(", ", "... ")
    text = text.replace("! ", "!... ")
    text = text.replace("? ", "?... ")
    return text

def make_show(filename, raw_text):
    safe_text = apply_speech_rhythm(raw_text)
    inbox_path = os.path.expanduser(f"~/AntiVavilon/inbox/{filename}")
    
    tts = gTTS(text=safe_text, lang='ru')
    tts.save(inbox_path)
    print(f"📥 [InBox] Ролик обработан и отправлен в ОТК: {filename}")

if __name__ == "__main__":
    # Тест обычного разговорного диалога
    test_dialog = (
        "Здравствуйте друзья! Короче, сегодня отличная погода, потому что на станцию пришел новый состав. "
        "Конечно, работа не легкая, но вообще мы справляемся хорошо!"
    )
    make_show("test_natural_speech.mp3", test_dialog)
    
    # Запуск ОТК
    subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)

# Функция генерации часовой отбивки
def make_time_jingle():
    from time_helper import get_time_phrase
    text = get_time_phrase()
    make_show("time_signal.mp3", text)
