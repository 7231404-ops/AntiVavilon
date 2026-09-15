import os

text = "Внимание всем автосервисам и диагностам России! Забудьте про сбои и зависания USB-осциллографов. Встречайте DIAMAG 3 — профессиональный российский мотор-тестер нового поколения. Шесть каналов, полная гальваническая развязка на один киловольт и главное — надежный Ethernet-интерфейс с кабелем до двадцати метров. Анализ эффективности цилиндров Шульгина, скрипт Пэ-Икс и диагностика зажигания в реальном времени. DIAMAG 3 — эталон точной диагностики от Калининграда до Владивостока. Подробности на официальном форуме Диам_аг точка ру!"

print("🎙️ Синтез федерального ролика DIAMAG 3 для РФ...")
tts_cmd = f'python3 -c "from gtts import gTTS; tts = gTTS(text=\'{text}\', lang=\'ru\', slow=False); tts.save(\'/data/data/com.termux/files/home/AntiVavilon/diamag_ru_voice.mp3\')"'
os.system(tts_cmd)

print("⚙️ Сведение с промышленной подложкой...")
mix_cmd = """
ffmpeg -y \
  -i ~/AntiVavilon/diamag_ru_voice.mp3 \
  -i ~/AntiVavilon/effects/free/applause.wav \
  -filter_complex "\
    [0:a]volume=1.3,dynaudnorm=p=0.9[voice]; \
    [1:a]volume=0.2,adelay=100|100[app]; \
    [voice][app]amix=inputs=2:duration=first[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3
"""
os.system(mix_cmd)

print("✅ Федеральный ролик готов: 09_ad_diamag3_russia.mp3")
os.system("termux-media-player play ~/AntiVavilon/media/radio/09_ad_diamag3_russia.mp3")
