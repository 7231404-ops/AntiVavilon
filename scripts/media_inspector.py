#!/usr/bin/env python3
import os
import sys
import json
import base64
import subprocess
import urllib.request

WORK_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline/inspect_temp")
os.makedirs(WORK_DIR, exist_ok=True)

def analyze_video(video_path):
    if not os.path.exists(video_path):
        print(f"❌ Файл не найден: {video_path}")
        return

    print(f"🔍 [1/3] Извлечение ключевых кадров (Scene Detection): {video_path}")
    frames_pattern = os.path.join(WORK_DIR, "frame_%02d.jpg")
    # Очистка временной директории
    for f in os.listdir(WORK_DIR):
        os.remove(os.path.join(WORK_DIR, f))

    # Извлечение не более 6 ключевых кадров при смене планов
    cmd_frames = (
        f"ffmpeg -y -i '{video_path}' -vf 'select=gt(scene\\,0.4)' "
        f"-frames:v 6 -vsync vfr -q:v 3 '{frames_pattern}' >/dev/null 2>&1"
    )
    subprocess.run(cmd_frames, shell=True)

    # Запасной вариант: если сцена статична, берем 4 равномерных кадра
    extracted_frames = sorted([os.path.join(WORK_DIR, f) for f in os.listdir(WORK_DIR) if f.endswith('.jpg')])
    if not extracted_frames:
        cmd_fallback = f"ffmpeg -y -i '{video_path}' -vf 'fps=1/15' -frames:v 4 -q:v 3 '{frames_pattern}' >/dev/null 2>&1"
        subprocess.run(cmd_fallback, shell=True)
        extracted_frames = sorted([os.path.join(WORK_DIR, f) for f in os.listdir(WORK_DIR) if f.endswith('.jpg')])

    print(f"✅ Извлечено кадров: {len(extracted_frames)}")

    print("🎙 [2/3] Экстракция и нормализация аудиодорожки...")
    audio_path = os.path.join(WORK_DIR, "audio.mp3")
    cmd_audio = f"ffmpeg -y -i '{video_path}' -vn -ar 16000 -ac 1 -b:a 64k '{audio_path}' >/dev/null 2>&1"
    subprocess.run(cmd_audio, shell=True)
    
    if os.path.exists(audio_path):
        size_kb = os.path.getsize(audio_path) // 1024
        print(f"✅ Аудиодорожка готова ({size_kb} KB)")

    print("🧠 [3/3] Формирование мультимодального пакета телеметрии...")
    # Кодирование кадров в Base64 для передачи мультимодальному ядру
    encoded_frames = []
    for fpath in extracted_frames:
        with open(fpath, "rb") as f:
            encoded_frames.append(base64.b64encode(f.read()).decode("utf-8"))

    payload = {
        "source": os.path.basename(video_path),
        "frames_count": len(encoded_frames),
        "audio_extracted": os.path.exists(audio_path),
        "status": "READY_FOR_SYNTHESIS"
    }

    report_path = os.path.join(WORK_DIR, "inspect_manifest.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"🛡 Манифест анализа сформирован: {report_path}")
    print("\nСтруктура пакета:")
    print(json.dumps(payload, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 media_inspector.py /путь/к/видео.mp4")
    else:
        analyze_video(sys.argv[1])
