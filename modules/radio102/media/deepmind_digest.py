import asyncio
import edge_tts
import os

OUTPUT_PATH = os.path.expanduser("~/AntiVavilon/modules/radio102/media/04_deepmind_story_ru.mp3")

TEXT = (
    "В эфире познавательный выпуск радио АнтиВавилон. "
    "История Демиса Хассабиса и лаборатории DeepMind показала миру, как искусственный интеллект "
    "прошел путь от игр Atari и побед в Го до разгадки структуры белков в AlphaFold. "
    "Технологии будущего раскрывают свой потенциал тогда, когда служат созиданию и фундаментальной науке."
)

async def synthesize():
    communicate = edge_tts.Communicate(TEXT, "ru-RU-DmitryNeural")
    await communicate.save(OUTPUT_PATH)
    print(f"✅ Трек успешно записан: {OUTPUT_PATH}")

if __name__ == "__main__":
    asyncio.run(synthesize())
