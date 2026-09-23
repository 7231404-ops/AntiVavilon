#!/usr/bin/env python3
import os
import time
import asyncio
from datetime import datetime
import edge_tts

MEDIA_DIR = "/data/data/com.termux/files/home/AntiVavilon/media"
os.makedirs(MEDIA_DIR, exist_ok=True)

# Казахский и русский дикторы с живой радио-подачей
VOICE_KZ = "kk-KZ-DauletNeural"      # Мужской энергичный голос
VOICE_RU_M = "ru-RU-DmitryNeural"    # Мужской бархатный радио-голос
VOICE_RU_F = "ru-RU-SvetlanaNeural"  # Женский выразительный голос

async def generate_live_broadcast():
    now = datetime.now()
    hour = now.hour
    minute = now.minute

    # Точный текст с грамматической выверкой
    text_ru = (
        f"Салам, Костанай! В эфире Радио Тюбитейка. "
        f"Прямо сейчас в нашем любимом городе {hour} часов {minute:02d} минут. "
        f"Отличного настроения, держим ритм степи и слушаем лучший полиглот-эфир!"
    )

    text_kz = (
        f"Сәлем, Қостанай! Толқында Төбетейка радиосы. "
        f"Дәл қазір сағат {hour} болды. "
        f"Күндеріңіз сәтті өтсін, бізбен бірге болыңыздар!"
    )

    out_file = os.path.join(MEDIA_DIR, "00_live_kostanay_time.mp3")
    
    # Генерируем с динамической модуляцией скорости и тональности (+5% rate, +2Hz pitch для живости)
    communicate = edge_tts.Communicate(text_ru, VOICE_RU_M, rate="+6%", pitch="+1Hz")
    await communicate.save(out_file)
    print(f"[OK] Сгенерирован живой выпуск с точным временем: {hour}:{minute:02d}")

if __name__ == "__main__":
    asyncio.run(generate_live_broadcast())
