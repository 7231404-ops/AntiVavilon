# Module: Whisper Speech-to-Text (A18-STT)
import subprocess, json, requests, os

def record_and_transcribe():
    print("🎙️ Запись аудио (5 секунд)...")
    os.system("termux-microphone-record -f input.wav -d 5")
    print("🧠 Локальная транскрипция через whisper.cpp...")
    if not os.path.exists("./whisper.cpp/main"):
        print("⚠️ whisper.cpp еще не скомпилирован!")
        return None
    result = subprocess.run(["./whisper.cpp/main", "-m", "whisper.cpp/models/ggml-tiny.en.bin", "-f", "input.wav", "-oj"], capture_output=True)
    try:
        text = json.loads(result.stdout)[0]["text"]
        print(f"✅ Распознано: {text}")
        requests.post("http://localhost:8766/add_defect", json={"text": text})
        return text
    except Exception as e:
        print(f"❌ Ошибка распознавания: {e}")
        return None

if __name__ == "__main__":
    record_and_transcribe()
