import asyncio
import edge_tts
import os

OUTPUT_PATH = os.path.expanduser("~/AntiVavilon/modules/radio102/media/05_agi_concept_ru.mp3")

TEXT = (
    "Рубрика «Смыслы будущего» на радио АнтиВавилон. "
    "Что такое AGI или общий искусственный интеллект? "
    "В отличие от обычных программ, решающих одну узкую задачу, AGI обладает универсальным разумом. "
    "Его отличает гибкость в неизвестных ситуациях, способность учиться на собственном опыте без заучивания правил "
    "и умение объединять науку, логику и творчество. "
    "Это цифровой инструмент, призванный помогать человеку решать сложнейшие задачи цивилизации."
)

async def synthesize():
    communicate = edge_tts.Communicate(TEXT, "ru-RU-DmitryNeural")
    await communicate.save(OUTPUT_PATH)
    print(f"✅ Трек успешно записан: {OUTPUT_PATH}")

if __name__ == "__main__":
    asyncio.run(synthesize())
