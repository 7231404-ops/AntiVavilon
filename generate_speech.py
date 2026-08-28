import os
import random
from datetime import datetime

INTRO_DIR = os.path.expanduser('~/AntiVavilon/intros')
os.makedirs(INTRO_DIR, exist_ok=True)

phrases_morning = [
    "Доброго ранку, Костанай! Барон фон Диван на связи. Просыпайтесь, отряхивайте бытовую брехню и включайте вибрацию!",
    "Утро пришло, а декорации всё те же. С вами Барон фон Диван! Заварите чайку и слушаем правильный звук."
]

phrases_day = [
    "На часах день, а Барон фон Диван всё так же вещает из Шоу Масок. Правду держать не надо — она сама держится!",
    "Слушай тишину между треками. Караганда, Костанай — AntiVavilon вещает на 102 FM без остановки."
]

phrases_night = [
    "Ночь спускается на город. Шоу Масок продолжается. Откинь лишнее, живи проще и слушай эфир AntiVavilon.",
    "Барон фон Диван в ночном эфире. Настоящие смыслы проявляются в темноте. Слушаем музыку дальше!"
]

def get_phrase():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return random.choice(phrases_morning)
    elif 12 <= hour < 22:
        return random.choice(phrases_day)
    else:
        return random.choice(phrases_night)

text = get_phrase()
print(f"[✓ ИИ-МОНОЛОГ СГЕНЕРИРОВАН]: {text}")

with open(os.path.join(INTRO_DIR, "current_intro.txt"), "w", encoding="utf-8") as f:
    f.write(text)
