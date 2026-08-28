import asyncio
import os
from datetime import datetime
import edge_tts

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
os.makedirs(RADIO_DIR, exist_ok=True)

async def inject_live_time_and_weather():
    now = datetime.now()
    hour = now.strftime("%H")
    minute = now.strftime("%M")
    now_str = now.strftime("%H:%M")
    
    # 1. Формирование динамического текста с точным временем Костаная
    text_ru = f"Точное время. В Костанае {hour} часов {minute} минут. В эфире ночной информационный контур Радио-102. Температура в норме, поезда КТЖ следуют по расписанию."
    text_kk = f"Қостанай уақыты бойынша сағат {hour} болды. Радио-102 толқынында түнгі тыныштық пен жағымды әуендер."

    print(f"\n⏱ [Live Time Injector] Синтез точного времени Костаная ({now_str})...")
    
    # 2. Озвучка на лету (RU и KK)
    path_ru = os.path.join(RADIO_DIR, "00_TIME_SIGNAL_KOSTANAY_RU.mp3")
    path_kk = os.path.join(RADIO_DIR, "00_TIME_SIGNAL_KOSTANAY_KK.mp3")
    
    comm_ru = edge_tts.Communicate(text_ru, "ru-RU-DmitryNeural")
    await comm_ru.save(path_ru)
    print(f" • Озвучено (RU): {path_ru}")

    comm_kk = edge_tts.Communicate(text_kk, "kk-KZ-AigulNeural")
    await comm_kk.save(path_kk)
    print(f" • Озвучено (KK): {path_kk}")

    print(f"✅ Динамические позывные времени для {now_str} успешно добавлены в эфир!\n")

if __name__ == "__main__":
    asyncio.run(inject_live_time_and_weather())
