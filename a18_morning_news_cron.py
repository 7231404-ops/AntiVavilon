import asyncio
import os
from datetime import datetime
import edge_tts

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
os.makedirs(RADIO_DIR, exist_ok=True)

async def generate_morning_news():
    now = datetime.now()
    date_str = now.strftime("%d.%m.%Y")
    
    text_ru = (
        f"Доброе утро, Костанай! В эфире Радио-102 утренний информационный выпуск за {date_str}. "
        "Погода в регионе стабильная. Станция Костанай-1 и грузовой узел ТЧЭ-20 работают в штатном режиме, "
        "транзитные поезда следуют строго по графику. Автозавод СарыаркаАвтоПром и предприятия города начали утреннюю смену. "
        "Удачного и продуктивного рабочего дня!"
    )
    
    text_kk = (
        f"Қайырлы таң, Қостанай! Радио-102 толқынында {date_str} жылғы таңғы ақпараттық бағдарлама. "
        "Қостанай-1 станциясы мен көлік торабы қалыпты жұмыс істеуде. Күніңіз табысты және берекелі өтсін!"
    )

    print(f"\n🌅 [Morning News Generator] Запись утреннего выпуска за {date_str}...")
    
    path_ru = os.path.join(RADIO_DIR, "00_MORNING_NEWS_LIVE_RU.mp3")
    path_kk = os.path.join(RADIO_DIR, "00_MORNING_NEWS_LIVE_KK.mp3")
    
    await edge_tts.Communicate(text_ru, "ru-RU-DmitryNeural").save(path_ru)
    print(f" • Озвучен утренний выпуск (RU): {path_ru}")
    
    await edge_tts.Communicate(text_kk, "kk-KZ-AigulNeural").save(path_kk)
    print(f" • Озвучен утренний выпуск (KK): {path_kk}")
    
    print("✅ Утренние новости Костаная встали во главу эфира Радио-102!\n")

if __name__ == "__main__":
    asyncio.run(generate_morning_news())
