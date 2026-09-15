import os
import asyncio
import edge_tts

# Полный контроль произношения: 'Диама́к Три', 'Ю Эс Би', 'Кило во́льт'
TEXT = "Внимание всем автосервисам и диагностам России! Забудьте про сбои и зависания стандартных Ю Эс Би осциллографов. Встречайте Диама́к Три — профессиональный мотор-тестер нового поколения! Шесть каналов, полная гальваническая развязка на один кило во́льт, и главное — надежный Эзерне́т интерфейс с кабелем до двадцати метров! Анализ эффективности цилиндров Шульгина́, скрипт Пэ-Икс и диагностика зажигания в реальном времени. Диама́к Три — эталон точной диагностики от Калининграда до Владивостока! Подробности на официальном форуме диама́к точка ру!"

VOICE = "ru-RU-DmitryNeural"
OUTPUT_VOICE = "/data/data/com.termux/files/home/AntiVavilon/diamag_ru_perfect.mp3"

async def generate():
    communicate = edge_tts.Communicate(TEXT, VOICE, rate="+5%", pitch="+2Hz")
    await communicate.save(OUTPUT_VOICE)

print("🎙️ Запись чистого дикторского голоса с фонетикой 'Диама́к Три'...")
asyncio.run(generate())

print("⚙️ Сведение и нормализация...")
mix_cmd = """
ffmpeg -y \
  -i ~/AntiVavilon/diamag_ru_perfect.mp3 \
  -i ~/AntiVavilon/effects/free/applause.wav \
  -filter_complex "\
    [0:a]volume=1.4,dynaudnorm=p=0.9[voice]; \
    [1:a]volume=0.2,adelay=150|150[app]; \
    [voice][app]amix=inputs=2:duration=first[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3
"""
os.system(mix_cmd)

print("🔥 Эталонный рекламный ролик готов!")
os.system("termux-media-player stop")
os.system("termux-media-player play ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3")
