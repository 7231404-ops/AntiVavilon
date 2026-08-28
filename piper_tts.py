import subprocess
import os

PIPER_PATH = "/data/data/com.termux/files/home/AntiVavilon/\~/piper/piper/piper"
MODEL_PATH = "/data/data/com.termux/files/home/piper/piper/voices/ru_RU-lyuba-medium.onnx"

def speak_local(text: str, output_file: str = None):
    if output_file is None:
        output_file = f"local_speech_{int(os.times()[4])}.wav"

    try:
        cmd = [PIPER_PATH, "--model", MODEL_PATH, "--output_file", output_file]
        result = subprocess.run(cmd, input=text.encode('utf-8'), capture_output=True)
        
        if result.returncode == 0:
            print(f"✅ Локальный TTS: {output_file}")
            os.system(f"play {output_file} 2>/dev/null || true")
            return output_file
        else:
            print(f"❌ Piper ошибка: {result.stderr.decode()}")
            return None
    except Exception as e:
        print(f"❌ Ошибка Piper: {e}")
        return None

if __name__ == "__main__":
    speak_local("Привет, это локальный TTS от A18.")
