import os
import random
from datetime import datetime
from gtts import gTTS

INTRO_DIR = os.path.expanduser('~/AntiVavilon/intros')
os.makedirs(INTRO_DIR, exist_ok=True)

phrases_morning = [
    "Доброго ранку, Костанай! Барон фон Диван на связи. Просыпайтесь, отряхивайте бытовую брехню и включайте вибрацию!",
    "Утро пришло, а декорации всё те же. С вами Барон фон Диван! Заварите чайку и слушаем правильный звук."
]

phrases_day = [
    "На часах день, а Барон фон Диван всё так же вещает из Шоу Масок. Правду держать не надо — она сама держится!",
    "Слушай тишину между треками. AntiVavilon вещает на 102 FM без остановки."
]

phrases_night = [
    "Ночь спускается на город. Шоу Масок продолжается. Откинь лишнее, живи проще и слушай эфир AntiVavilon.",
    "Барон фон Диван в ночном эфире. Настоящие смыслы проявляются в темноте. Слушаем музыку дальше!"
]

def generate_voice_intro():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        text = random.choice(phrases_morning)
    elif 12 <= hour < 22:
        text = random.choice(phrases_day)
    else:
        text = random.choice(phrases_night)

    output_file = os.path.join(INTRO_DIR, f"intro_{int(datetime.now().timestamp())}.mp3")
    
    # Генерация речи через gTTS (русский голос)
    tts = gTTS(text=text, lang='ru', slow=False)
    tts.save(output_file)
    
    print(f"[✓ ИИ-ГОЛОС СГЕНЕРИРОВАН]: {output_file}")
    return output_file

if __name__ == '__main__':
    generate_voice_intro()
