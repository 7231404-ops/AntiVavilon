import os
import re
import urllib.request
import json
import asyncio
import edge_tts
from datetime import datetime

OUTPUT_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/media")
DOCS_DIR = os.path.expanduser("~/AntiVavilon/docs")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

# Словарь погодных условий для 3 языков
WEATHER_TRANSLATIONS = {
    "Clear": {"ru": "ясно", "kz": "ашық", "en": "clear"},
    "Sunny": {"ru": "солнечно", "kz": "күн ашық", "en": "sunny"},
    "Partly cloudy": {"ru": "переменная облачность", "kz": "ауыспалы бұлтты", "en": "partly cloudy"},
    "Cloudy": {"ru": "облачно", "kz": "бұлтты", "en": "cloudy"},
    "Overcast": {"ru": "пасмурно", "kz": "тұнжыраған бұлтты", "en": "overcast"},
    "Mist": {"ru": "туманно", "kz": "тұман", "en": "misty"},
    "Light rain": {"ru": "небольшой дождь", "kz": "аздаған жаңбыр", "en": "light rain"},
    "Moderate rain": {"ru": "дождь", "kz": "жаңбыр", "en": "moderate rain"},
    "Heavy rain": {"ru": "сильный дождь", "kz": "нөсер жаңбыр", "en": "heavy rain"},
    "Patchy rain possible": {"ru": "возможен кратковременный дождь", "kz": "өткінші жаңбыр болуы мүмкін", "en": "patchy rain possible"}
}

def get_weather_data():
    try:
        url = "https://wttr.in/Kostanay?format=j1"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            curr = data['current_condition'][0]
            raw_desc = curr['weatherDesc'][0]['value']
            trans = WEATHER_TRANSLATIONS.get(raw_desc, {"ru": "переменная облачность", "kz": "ауыспалы бұлтты", "en": "partly cloudy"})
            return {
                "temp": curr['temp_C'],
                "feels": curr['FeelsLikeC'],
                "wind": curr['windspeedKmph'],
                "desc_ru": trans["ru"],
                "desc_kz": trans["kz"],
                "desc_en": trans["en"]
            }
    except Exception:
        return {
            "temp": "15",
            "feels": "13",
            "wind": "12",
            "desc_ru": "переменная облачность",
            "desc_kz": "ауыспалы бұлтты",
            "desc_en": "partly cloudy"
        }

def get_regional_news():
    news_titles = []
    try:
        url = "https://kstnews.kz/category/news/"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            matches = re.findall(r'<a[^>]+class="[^"]*news-item__title[^"]*"[^>]*>(.*?)</a>', html)
            if not matches:
                matches = re.findall(r'<h[23][^>]*><a[^>]*>(.*?)</a></h[23]>', html)
            for m in matches:
                clean = re.sub(r'<[^>]+>', '', m).strip()
                if clean and len(clean) > 15 and clean not in news_titles:
                    news_titles.append(clean)
                if len(news_titles) >= 2:
                    break
    except Exception:
        pass
    return news_titles

async def generate_track(text: str, voice: str, filename: str):
    target_path = os.path.join(OUTPUT_DIR, filename)
    docs_path = os.path.join(DOCS_DIR, filename)
    print(f"🎙 Синтез [{filename}] голосом {voice}...")
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(target_path)
    os.system(f"cp {target_path} {docs_path}")
    print(f"✅ Готово: {filename}")

async def main():
    w = get_weather_data()
    news = get_regional_news()
    
    # 1. Текст на казахском языке
    kz_text = (
        f"Қайырлы таң, Қостанай! Эфирде АнтиВавилон A18 ақпараттық қызметі. "
        f"Қазір Қостанайда ауа райы {w['desc_kz']}, ауа температурасы плюс {w['temp']} градус, "
        f"сезілуі плюс {w['feels']} градус. Желдің жылдамдығы сағатына {w['wind']} километр. "
        f"Облыс бойынша егін жинау науқаны қарқынды жүруде. Қала қызметтері қалыпты режимде жұмыс істеуде. "
        f"Күндеріңіз сәтті өтсін!"
    )
    
    # 2. Текст на русском языке
    news_ru = (" Главные события: " + ". ".join(news) + ".") if news else " Городские службы и транспорт работают в штатном режиме."
    ru_text = (
        f"Доброе утро, Костанай! В эфире информационная служба АнтиВавилон A18. "
        f"В Костанае сейчас {w['desc_ru']}, температура воздуха плюс {w['temp']} градусов, "
        f"по ощущениям плюс {w['feels']}. Ветер {w['wind']} километров в час.{news_ru} "
        f"Инфраструктура A18 Core активна. Удачного дня!"
    )
    
    # 3. Текст на английском языке
    en_text = (
        f"Good morning, Kostanay! This is the AntiBabylon A18 news broadcast. "
        f"Current weather in Kostanay is {w['desc_en']}, temperature is plus {w['temp']} degrees Celsius, "
        f"feels like {w['feels']} degrees. Wind speed is {w['wind']} kilometers per hour. "
        f"Regional harvest campaigns and city municipal services are operating as scheduled. "
        f"A18 Core autonomous infrastructure is active. Have a productive day!"
    )
    
    # Запуск генерации 3 языковых дорожек
    await generate_track(kz_text, "kk-KZ-DauletNeural", "03_news_kostanay_kz.mp3")
    await generate_track(ru_text, "ru-RU-DmitryNeural", "03_news_kostanay_ru.mp3")
    await generate_track(en_text, "en-US-ChristopherNeural", "03_news_kostanay_en.mp3")
    
    # 4. Сборка единого мультиязычного потока
    multilingual_text = f"{kz_text} ... {ru_text} ... {en_text}"
    await generate_track(multilingual_text, "ru-RU-DmitryNeural", "03_news_kostanay_multilingual.mp3")
    
    print("\n🎉 Все 3 языковых выпуска успешно сгенерированы и загружены в эфир!")

if __name__ == "__main__":
    asyncio.run(main())
