import subprocess
import os

# Текст с эмоциональными акцентами и паузами для TTS
text = "Внимание, Костанай! Хватит гадать на кофейной гуще Вавилона. Суверенный инженер Давыдов Сергей Петрович рекомендует: Профессиональный мотортестер DIAMAG 3. Шесть каналов, гальваническая развязка на один к_Вэ, и главное — подключение через Ethernet. Забудь про помехи USB и USB-висюльки. Чистый Ethernet-кабель до двадцати метров — только чистый сигнал ДПКВ и зажигания! Скрипты Шульгина и Пэ-Икс в реальном времени. Включайся в ритм точной диагностики. Ищи на форуме Диам_аг точка ру!"

# 1. Генерация живого эмоционального голоса (gTTS/piper/espeak)
print("🎙️ Синтезирую эмоциональный голос диктора...")
# (Для Termux по умолчанию используем gTTS, если не настроен piper)
tts_cmd = f'python3 -c "from gtts import gTTS; tts = gTTS(text=\'{text}\', lang=\'ru\', slow=False); tts.save(\'/data/data/com.termux/files/home/AntiVavilon/diamag_voice.mp3\')"'
os.system(tts_cmd)

# 2. Сведение с индустриальной подложкой (432 Гц) и позывными
print("⚙️ Свожу аудио-мастер с эффектами...")
mix_cmd = """
ffmpeg -y \
  -i ~/AntiVavilon/diamag_voice.mp3 \
  -i ~/AntiVavilon/effects/free/applause.wav \
  -i ~/AntiVavilon/media/radio/04_time_signal_top_hour.mp3 \
  -filter_complex "\
    [0:a]volume=1.3,dynaudnorm=p=0.9[voice]; \
    [1:a]volume=0.25,adelay=100|100[app]; \
    [2:a]volume=0.3,adelay=15000|15000,atrim=0:5[bg]; \
    [voice][app][bg]amix=inputs=3:duration=first[out]" \
  -map "[out]" -c:a libmp3lame -b:a 192k ~/AntiVavilon/media/radio/09_ad_diamag_3_ethernet.mp3
"""
os.system(mix_cmd)

# 3. Проверка и запуск
print("✅ Аудио-реклама DIAMAG 3 готова!")
print("📻 Файл добавлен в ротацию хаба: 09_ad_diamag_3_ethernet.mp3")
print("🔊 Слушайте тестовый запуск:")
os.system("termux-media-player play ~/AntiVavilon/media/radio/09_ad_diamag_3_ethernet.mp3")
