from gtts import gTTS
import os
from datetime import datetime

def speak_gtts(text: str, lang: str = "ru", filename: str = None):
    """TTS через gTTS"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"gtts_speech_{timestamp}.mp3"

    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(filename)
        print(f"✅ gTTS: {filename}")
        os.system(f"play {filename} 2>/dev/null || true")
        return filename
    except Exception as e:
        print(f"❌ gTTS ошибка: {e}")
        return None

if __name__ == "__main__":
    speak_gtts("Привет, это gTTS от A18 Mustang.")
