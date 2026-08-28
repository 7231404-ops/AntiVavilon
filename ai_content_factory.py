import os
import time
import random
import requests

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio')

# Наборы промптов для создания полноценных спетых песен и частушек
SUNO_TASKS = [
    {
        "prompt": "Веселая русская народная частушка про нейросети и радио, задорный женский вокал, баян, плясовая",
        "tags": "russian folk, chastushka, accordion, upbeat, female vocal",
        "title": "Частушка AI",
        "dir": "comedy"
    },
    {
        "prompt": "Бодрый кавер про городские новости и погоду, мужской рок вокал, гитарный драйв",
        "tags": "indie rock, upbeat, male vocal, energetic",
        "title": "Городской Рок",
        "dir": "covers"
    }
]

def generate_suno_track():
    task = random.choice(SUNO_TASKS)
    out_dir = os.path.join(BASE_DIR, task["dir"])
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"[🎶 SUNO-AI] Запрос на сборку СПЕТОЙ песни: '{task['prompt']}'...")
    
    # Эндпоинт для отправки задачи в Suno API (требует ваш SUNO_API_KEY)
    # response = requests.post(
    #     "https://api.sunoapi.org/api/v1/gateway/generate",
    #     json={"prompt": task["prompt"], "tags": task["tags"], "title": task["title"]},
    #     headers={"Authorization": "Bearer YOUR_SUNO_API_KEY"}
    # )
    
    # Временный локальный индикатор ожидания
    print(f"[✓ SUNO-AI] Задача на спелый вокал сформирована для категории: {task['dir']}")

def trigger_shorts_render():
    os.system('python3 ~/AntiVavilon/shorts_generator.py &')

if __name__ == '__main__':
    print("[🚀 FACTORY] Старт музыкально-вокальной генерации...")
    generate_suno_track()
    trigger_shorts_render()
