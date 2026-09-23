import asyncio
import edge_tts
import os

JINGLES_DIR = os.path.expanduser('~/AntiVavilon/music/jingles')
os.makedirs(JINGLES_DIR, exist_ok=True)
VOICE = "ru-RU-DmitryNeural"

JINGLES_TEXTS = [
    ("jingle_1.mp3", "В эфире Радио-102 Тюбитейка. Музыка степного резонанса на частоте 432 Герца."),
    ("jingle_2.mp3", "Радио Тюбитейка. Автономное вещание узла Анти-Вавилон. Чистый звук."),
    ("jingle_3.mp3", "Вы слушаете Радио-102. Прямой эфир, живой поток, гармония частот.")
]

async def make_jingle(filename, text):
    output_path = os.path.join(JINGLES_DIR, filename)
    communicate = edge_tts.Communicate(text, VOICE, rate="+0%", pitch="-2Hz")
    await communicate.save(output_path)
    print(f"✅ Голосовой джингл готов: {filename}")

async def main():
    for filename, text in JINGLES_TEXTS:
        await make_jingle(filename, text)

if __name__ == '__main__':
    asyncio.run(main())
