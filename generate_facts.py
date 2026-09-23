#!/usr/bin/env python3
import os
import asyncio
import edge_tts

FACTS = [
    "Рубрика Знаете ли вы. Радио Тюбитейка работает в непрерывном круглосуточном режиме 24 на 7. Это нон-стоп источник музыки и информации для жителей Костаная и всего Казахстана.",
    "Рубрика Знаете ли вы. Этнический колорит — редкая особенность нашей станции. Радио Тюбитейка сохраняет культурное наследие Великой Степи и знакомит слушателей с традиционным звучанием.",
    "Рубрика Знаете ли вы. Погода в Костанае — важная часть нашего эфира. В степном регионе актуальные метеоданные помогают планировать день и поддерживать ритм жизни."
]

VOICE = "ru-RU-DmitryNeural"
OUT_DIR = "/data/data/com.termux/files/home/AntiVavilon/media/jingles"

async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for idx, fact in enumerate(FACTS, 1):
        out_path = os.path.join(OUT_DIR, f"fact_{idx}.mp3")
        communicate = edge_tts.Communicate(fact, VOICE)
        await communicate.save(out_path)
        print(f"Готово: {out_path}")

if __name__ == "__main__":
    asyncio.run(main())
