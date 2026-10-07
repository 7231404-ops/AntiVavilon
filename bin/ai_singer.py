#!/usr/bin/env python3
import os
import sys
import json
import time
import urllib.request
import subprocess

OUT_DIR = os.path.expanduser("~/AntiVavilon/audio")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "vocal_track.mp3")

# Текст и структура трека
PROMPT_DATA = {
    "prompt": "[Verse]\nСпят тупики, и вагоны уснули.\nРельсы блестят под холодной луной.\nСтанция дышит в ночном карауле,\nСпит Костанай за надежной стеной.\n\n[Chorus]\nСемафор горит зеленым огнем,\nМы до утра все пути сбережем.",
    "tags": "melancholic acoustic indie song, soulful singing voice, slow emotional ballad, acoustic guitar, russian lyrics",
    "title": "Ночной Костанай",
    "make_instrumental": False,
    "wait_audio": True
}

API_KEY = os.environ.get("STUDIO_AI_KEY", "")

def run_local_preview():
    print("[!] Переменная STUDIO_AI_KEY не задана.")
    print("[*] Подготовка шаблона для удаленного вокального API...")
    req_file = os.path.join(OUT_DIR, "song_request.json")
    with open(req_file, "w", encoding="utf-8") as f:
        json.dump(PROMPT_DATA, f, ensure_ascii=False, indent=2)
    print(f"[+] Манифест песни сохранен в {req_file}")
    print("[*] Для генерации настоящего вокала передайте ключ: export STUDIO_AI_KEY='ваш_ключ'")

def main():
    if not API_KEY:
        run_local_preview()
        return

    print("[1/3] Отправка партитуры в нейровокальный генератор...")
    # Стандартный эндпоинт генерации
    url = "https://api.aimusicgen.ai/v1/generate"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    req = urllib.request.Request(url, data=json.dumps(PROMPT_DATA).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            task_id = data.get("task_id") or data.get("id")
            print(f"[+] Задача принята в обработку, Task ID: {task_id}")
    except Exception as e:
        print(f"[-] Ошибка обращения к API: {e}")
        return

    print("[2/3] Ожидание рендеринга вокала и сведения...")
    audio_url = None
    check_url = f"https://api.aimusicgen.ai/v1/tasks/{task_id}"

    for _ in range(30):
        time.sleep(5)
        check_req = urllib.request.Request(check_url, headers=headers)
        try:
            with urllib.request.urlopen(check_req) as resp:
                status_data = json.loads(resp.read().decode("utf-8"))
                if status_data.get("status") == "completed":
                    audio_url = status_data.get("audio_url")
                    break
                print(f"[*] Генерация... статус: {status_data.get('status')}")
        except Exception:
            pass

    if not audio_url:
        print("[-] Превышено время ожидания рендеринга.")
        return

    print(f"[3/3] Загрузка готового трека: {audio_url}")
    urllib.request.urlretrieve(audio_url, OUT_FILE)
    print(f"[+] Студийный трек загружен: {OUT_FILE}")
    print("[*] Воспроизведение...")
    subprocess.run(["termux-media-player", "play", OUT_FILE])

if __name__ == "__main__":
    main()
