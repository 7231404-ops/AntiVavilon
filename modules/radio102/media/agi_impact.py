import asyncio
import edge_tts
import os

OUTPUT_PATH = os.path.expanduser("~/AntiVavilon/modules/radio102/media/06_agi_impact_ru.mp3")

TEXT = (
    "Рубрика «Будущее цивилизации» на радио АнтиВавилон. "
    "Создание общего искусственного интеллекта станет поворотной точкой в истории. "
    "AGI способен ускорить научный прогресс в тысячи раз: находить лекарства от неизлечимых болезней, "
    "решать климатические вызовы и полностью перестроить экономические модели. "
    "Но вместе с колоссальной мощью приходит и главная ответственность: удержать баланс созидания "
    "и обеспечить гармоничное развитие технологий на благо человечества."
)

async def synthesize():
    communicate = edge_tts.Communicate(TEXT, "ru-RU-DmitryNeural")
    await communicate.save(OUTPUT_PATH)
    print(f"✅ Трек успешно записан: {OUTPUT_PATH}")

if __name__ == "__main__":
    asyncio.run(synthesize())
