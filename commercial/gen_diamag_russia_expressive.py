import os

# 1. Подтягиваем модуль нейросетевых голосов
os.system("pip install edge-tts >/dev/null 2>&1")

import asyncio
import edge_tts

# Разметка текста с точными ударениями и нормализацией
TEXT = "Внимание всем автосервисам и диагностам России! Забудьте про сбои и зависания стандартных У-Эс-Бэ осциллографов. Встречайте Диама́г 3 — профессиональный мотор-тестер нового поколения! Шесть каналов, полная гальваническая развязка на один килово́льт и главное — надежный Эзерне́т интерфейс с кабелем до двадцати метров! Анализ эффективности цилиндров Шульгина́, скрипт Пэ-Икс и диагностика зажигания в реальном времени. Диама́г 3 — эталон точной диагностики от Калининграда до Владивостока! Подробности на официальном форуме диама́г точка ру!"

VOICE = "ru-RU-DmitryNeural"  # Эмоциональный мужской голос
OUTPUT_VOICE = "/data/data/com.termux/files/home/AntiVavilon/diamag_ru_expressive.mp3"

async def generate():
    # Настройки: +12% к скорости для драйва, +3Hz для бодрого тона
    communicate = edge_tts.Communicate(TEXT, VOICE, rate="+12%", pitch="+3Hz")
    await communicate.save(OUTPUT_VOICE)

print("🎙️ Синтезирую живой эмоциональный голос Дмитрия...")
asyncio.run(generate())

# 2. Сведение с промышленным звуковым эффектом
print("⚙️ Мастеринг и частотная выправка...")
mix_cmd = """
ffmpeg -y \
  -i ~/AntiVavilon/diamag_ru_expressive.mp3 \
  -i ~/AntiVavilon/effects/free/applause.wav \
  -filter_complex "\
    [0:a]volume=1.4,dynaudnorm=p=0.9[voice]; \
    [1:a]volume=0.2,adelay=200|200[app]; \
    [voice][app]amix=inputs=2:duration=first[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3
"""
os.system(mix_cmd)

print("🔥 Эмоциональный ролик для РФ сгенерирован и замещен!")
os.system("termux-media-player stop")
os.system("termux-media-player play ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3")
