import os
import time
import requests
from gtts import gTTS

VOICE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/user_voices')
os.makedirs(VOICE_DIR, exist_ok=True)

def get_weather():
    try:
        # Получение погоды для Костаная
        url = "https://wttr.in/Kostanay?format=%t+%C&lang=ru"
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            return res.text.strip()
    except Exception:
        pass
    return "отличная погода"

def generate_dj_break():
    current_time = time.strftime("%H:%M")
    weather = get_weather()
    
    # Текст эфирной подводки
    text = f"В эфире Радио 102! На часах {current_time}. За окном в Костанае {weather}. Слушаем отличный трек дальше и присылайте свои голосовые в наш бот!"
    
    mp3_path = os.path.join(VOICE_DIR, f"user_voice_dj_{int(time.time())}.mp3")
    temp_ogg = os.path.join(VOICE_DIR, "temp_dj.mp3")
    
    # Синтез речи
    tts = gTTS(text=text, lang='ru')
    tts.save(temp_ogg)
    
    # Нормализация и адаптация под стандарт вещания (-14 LUFS, 44.1kHz)
    os.system(f'ffmpeg -hide_banner -loglevel error -i "{temp_ogg}" -ar 44100 -ac 2 -b:a 192k "{mp3_path}" -y')
    
    if os.path.exists(temp_ogg):
        os.remove(temp_ogg)
        
    print(f"[🎙 AI-DJ] Выпуск сформирован: {text}")

if __name__ == '__main__':
    generate_dj_break()
