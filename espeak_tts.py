import os
import subprocess

def speak_espeak(text: str, lang: str = "ru", speed: int = 150):
    """Простой TTS через espeak-ng"""
    try:
        filename = f"espeak_{int(os.times()[4])}.wav"
        cmd = ["espeak-ng", "-v", lang, "-s", str(speed), "-w", filename, text]
        subprocess.run(cmd, check=True)
        print(f"✅ espeak: {filename}")
        os.system(f"play {filename} 2>/dev/null || true")
        return filename
    except Exception as e:
        print(f"❌ espeak ошибка: {e}")
        return None

if __name__ == "__main__":
    speak_espeak("Привет, это тест espeak от A18.")
