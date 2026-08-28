import subprocess
import sys
import os

WHISPER_BIN = os.path.expanduser("~/whisper.cpp/main")
MODEL_PATH = os.path.expanduser("~/whisper.cpp/models/ggml-tiny.bin")

def transcribe_audio(file_path):
    if not os.path.exists(file_path):
        return ""
    
    # Конвертация любого аудиотрека в 16kHz WAV для whisper.cpp
    wav_path = file_path + ".wav"
    subprocess.run(["ffmpeg", "-y", "-i", file_path, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Запуск C++ движка
    cmd = [WHISPER_BIN, "-m", MODEL_PATH, "-f", wav_path, "-l", "ru", "-nt"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # Удаление временного файла
    if os.path.exists(wav_path):
        os.remove(wav_path)
        
    return result.stdout.strip()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = transcribe_audio(sys.argv[1])
        print(f"RESULTS:{text}")
