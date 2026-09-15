import os
import asyncio
import edge_tts

JINGLES_DIR = os.path.join(os.path.dirname(__file__), "jingles")
os.makedirs(JINGLES_DIR, exist_ok=True)

TEXTS = [
    "Вы слушаете автономное ИИ-радио A18. Несущая частота — четыреста тридцать два герца. Добро пожаловать в эфир.",
    "В эфире Костанай. Погода комфортная, настройки системы в норме. Наслаждайтесь гармоничным потоком.",
    "Канонический контур А-18. Каждая секунда эфира генерируется и верифицируется в реальном времени."
]

async def generate_jingles():
    """Автоматическая генерация голосовых заставок ведущего."""
    print("[AI-GEN] Генерация голосовых джинглов...")
    for i, text in enumerate(TEXTS):
        output_file = os.path.join(JINGLES_DIR, f"ai_jingle_{i+1}.mp3")
        # Используем естественный русский голос
        communicate = edge_tts.Communicate(text, "ru-RU-DmitryNeural")
        await communicate.save(output_file)
        print(f"[OK] Сгенерирован файл: {output_file}")

if __name__ == "__main__":
    asyncio.run(generate_jingles())
