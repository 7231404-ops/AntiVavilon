import os
import asyncio
import edge_tts

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")

items = {
    # Джинглы
    "jingles/jingle_01.mp3": "Радио 102! Твой город, твой ритм, твоя волна!",
    "jingles/jingle_02.mp3": "Костанай на связи. Радио 102 — музыка степей и городов.",
    
    # Рекламные блоки
    "ads/ad_bakery.mp3": "Свежая выпечка каждое утро на Большой Белой! Пекарня Костаная — тепло в каждом кусочке.",
    "ads/ad_coffee.mp3": "Устали в дороге? Заезжайте на кофе в Сервис-Центр Тобыл! Скорость, качество и лучший эспрессо.",
    
    # Квест дня
    "quests/quest_01.mp3": "Внимание, квест Шифроград! Первые три слушателя, приславших в нашего бота кодовое слово Тобыл, получат статус Почётного Инженера Эфира! Ждём ответ!"
}

async def generate():
    for path, text in items.items():
        full_path = os.path.join(RADIO_DIR, path)
        await edge_tts.Communicate(text, "ru-RU-DmitryNeural").save(full_path)
        print(f"[✓] Создан элемент: {path}")

if __name__ == "__main__":
    asyncio.run(generate())
