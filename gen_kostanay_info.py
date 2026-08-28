import os
import asyncio
import edge_tts

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
WEATHER_FILE = os.path.join(RADIO_DIR, "05_weather_kostanay_ru.mp3")
NEWS_FILE = os.path.join(RADIO_DIR, "03_news_kostanay_ru.mp3")

weather_text = "Здравствуйте! В Костанае сегодня 23 августа, около 20 градусов тепла, переменная облачность без осадков. Ночью температура опустится до 11 градусов. Ветер северо-западный, умеренный. Отличного воскресного вечера!"

news_text = "Новости Радио-102. В Костанае состоялся технический запуск крупнейшего в Казахстане крытого аквапарка. Также Горэлектросеть предупреждает о плановых ремонтных работах с отключением света в частном секторе с 24 августа."

async def main():
    await edge_tts.Communicate(weather_text, "ru-RU-SvetlanaNeural").save(WEATHER_FILE)
    await edge_tts.Communicate(news_text, "ru-RU-DmitryNeural").save(NEWS_FILE)
    print("[✓] Файлы 03_news и 05_weather с реальными новостями Костаная созданы!")

if __name__ == "__main__":
    asyncio.run(main())
