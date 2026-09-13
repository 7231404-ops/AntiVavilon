import asyncio
import edge_tts
import os

OUTPUT_PATH = os.path.expanduser("~/AntiVavilon/modules/radio102/media/07_agi_preparation_ru.mp3")

TEXT = (
    "Рубрика «Стратегия будущего» на радио АнтиВавилон. "
    "Как подготовиться к эре искусственного общего интеллекта? "
    "Главный навык нового времени — это не заучивание фактов, а управление агентными системами, "
    "стратегическое мышление и способность решать задачи в условиях неопределенности. "
    "Машины возьмут на себя рутину, но целеполагание, эмпатия и созидательный вектор остаются за человеком. "
    "Используйте технологии как инструмент масштабирования ваших идей."
)

async def synthesize():
    communicate = edge_tts.Communicate(TEXT, "ru-RU-DmitryNeural")
    await communicate.save(OUTPUT_PATH)
    print(f"✅ Трек успешно записан: {OUTPUT_PATH}")

if __name__ == "__main__":
    asyncio.run(synthesize())
