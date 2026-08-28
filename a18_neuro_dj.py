
CITIES = [
    {"name": "Костанай", "temp_day": "+28...+30°C", "focus": "Костанайская область"},
    {"name": "Рудный", "temp_day": "+27...+29°C", "focus": "Рудный и ССГПО"},
    {"name": "Астана", "temp_day": "+24...+26°C", "focus": "Республика Казахстан"}
]

import os
import sys
import time
import asyncio
import random
import requests
import edge_tts
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
JINGLES_DIR = os.path.join(BASE_DIR, "jingles")
QUESTS_DIR = os.path.join(BASE_DIR, "quests")

VOICES = ["ru-RU-DmitryNeural", "ru-RU-SvetlanaNeural"]

def log(msg):
    timestamp = datetime.now().strftime("[%H:%M:%S]")
    print(f"🧠 [A18 Neuro-DJ] {timestamp} {msg}", flush=True)

def get_live_weather():
    try:
        # Получаем данные о погоде в Костанае
        res = requests.get("https://wttr.in/Kostanay?format=%C,+температура+%t", timeout=5)
        if res.status_code == 200:
            return res.text.strip()
    except Exception:
        pass
    return "комфортная погода"

async def generate_speech(text, output_path, voice):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)

def generate_neuro_content():
    log("Запуск цикла генерации динамического нейро-контента...")
    weather_info = get_live_weather()
    
    intro_templates = [
        f"В эфире Радио 102, Костанай на связи! За окном сейчас {weather_info}. Заряжаемся энергией и слушаем музыку!",
        f"Вы слушаете Радио 102. Погода в Костанае: {weather_info}. Алгоритмы А-восемнадцать подбирают для вас лучший сет.",
        f"Инженерный пульс Костаная. На улице {weather_info}. Дальше по сетке — сочный музыкальный блок!"
    ]

    intro_text = random.choice(intro_templates)
    intro_file = os.path.join(JINGLES_DIR, f"neuro_intro_{int(time.time())}.mp3")
    asyncio.run(generate_speech(intro_text, intro_file, random.choice(VOICES)))
    log(f"Сгенерирована подводка с погодой ({weather_info}): {os.path.basename(intro_file)}")

def main():
    log("Модуль A18 Live Neuro-DJ запущен.")
    while True:
        try:
            generate_neuro_content()
        except Exception as e:
            log(f"Ошибка при генерации: {e}")
        time.sleep(7200)

if __name__ == "__main__":
    main()
