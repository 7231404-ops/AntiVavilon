import os
import asyncio
import edge_tts

# Полный контроль каждого слога и ударения
TEXT = "Внимание всем авто-сервисам и диагностам России! Забудьте про сбои и зависания стандартных Ю Эс Би ос-цил-ло-гра-фов. Встречайте Диа-маг Три! Профессиональный мотор-тестер нового поколения. Шесть каналов. Полная галь-ва-ни-че-ска-я развязка на один кило-вольт. И главное — надежный Эзернет интерфейс с кабелем до двадцати метров! Анализ эф-фек-тив-но-сти цилиндров Шуль-ги-на, скрипт Пэ-Икс и диагностика зажигания в реальном времени. Диа-маг Три — эталон точной диагностики от Калининграда до Владивостока! Подробности на официальном форуме диа-маг точка ру!"

VOICE = "ru-RU-DmitryNeural"
OUTPUT_VOICE = "/data/data/com.termux/files/home/AntiVavilon/diamag_ru_clear.mp3"

async def generate():
    # Скорость +0% (естественный дикторский темп) без спешки
    communicate = edge_tts.Communicate(TEXT, VOICE, rate="+0%", pitch="+1Hz")
    await communicate.save(OUTPUT_VOICE)

print("🎙️ Запись диктора с послоговой разметкой сложных слов...")
asyncio.run(generate())

print("⚙️ Мастеринг и сведение...")
mix_cmd = """
ffmpeg -y \
  -i ~/AntiVavilon/diamag_ru_clear.mp3 \
  -i ~/AntiVavilon/effects/free/applause.wav \
  -filter_complex "\
    [0:a]volume=1.4,dynaudnorm=p=0.9[voice]; \
    [1:a]volume=0.2,adelay=150|150[app]; \
    [voice][app]amix=inputs=2:duration=first[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3
"""
os.system(mix_cmd)

print("🔥 Чистый ролик сгенерирован!")
os.system("termux-media-player stop")
os.system("termux-media-player play ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3")
