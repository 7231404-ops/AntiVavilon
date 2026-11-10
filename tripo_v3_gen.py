import os
import sys
import time
import requests

API_KEY = os.environ.get("TRIPO_API_KEY")
if not API_KEY:
    env_file = os.path.expanduser("~/AntiVavilon/.env")
    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                if line.startswith("TRIPO_API_KEY="):
                    API_KEY = line.strip().split("=", 1)[1].strip('"').strip("'")
                    break

if not API_KEY:
    print("[!] Ошибка: TRIPO_API_KEY не обнаружен в окружении или ~/.env")
    sys.exit(1)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

prompt = sys.argv[1] if len(sys.argv) > 1 else "vintage analog radio transmitter 432hz, cyan glowing tubes, retro studio"
output_dir = os.path.expanduser("~/AntiVavilon/models_3d")
os.makedirs(output_dir, exist_ok=True)

print(f"[*] Инициализация генерации Tripo v3...")
print(f"[*] Промпт: {prompt}")

# 1. Постановка задачи генерации
payload = {
    "prompt": prompt,
    "model": "v3.1-20260211"
}

try:
    res = requests.post(
        "https://openapi.tripo3d.ai/v3/generation/text-to-model",
        headers=HEADERS,
        json=payload,
        timeout=30
    )
    data = res.json()
except Exception as e:
    print(f"[!] Ошибка сетевого запроса: {e}")
    sys.exit(1)

if data.get("code") != 0:
    print(f"[!] Сбой API: {data}")
    sys.exit(1)

task_id = data["data"]["task_id"]
print(f"[+] Задача зарегистрирована. Task ID: {task_id}")
print("[*] Опрос статуса (polling каждые 2 сек)...")

# 2. Опрос статуса до завершения
model_url = None
for cycle in range(150):
    time.sleep(2)
    try:
        r = requests.get(
            f"https://openapi.tripo3d.ai/v3/tasks/{task_id}",
            headers=HEADERS,
            timeout=30
        ).json()
    except Exception as e:
        print(f"[-] Ошибка опроса: {e}")
        continue

    status = r.get("data", {}).get("status")
    progress = r.get("data", {}).get("progress", 0)
    print(f"\r[>] Статус: {status} | Прогресс: {progress}%", end="", flush=True)

    if status == "success":
        print("\n[+] Генерация завершена успешно.")
        model_url = r["data"]["output"].get("model_url")
        break
    elif status in ("failed", "cancelled", "banned", "expired"):
        print(f"\n[!] Генерация прервана со статусом: {status}")
        print(r)
        sys.exit(1)

if not model_url:
    print("\n[!] Превышено время ожидания либо отсутствует output.model_url.")
    sys.exit(1)

# 3. Скачивание GLB до экспирации URL (лимит 5 минут)
local_filename = os.path.join(output_dir, f"model_{task_id[:8]}.glb")
print(f"[*] Загрузка бинарного ассета: {local_filename}...")
try:
    with requests.get(model_url, stream=True, timeout=60) as dl:
        dl.raise_for_status()
        with open(local_filename, "wb") as f:
            for chunk in dl.iter_content(chunk_size=8192):
                f.write(chunk)
    file_size_mb = os.path.getsize(local_filename) / (1024 * 1024)
    print(f"[OK] 3D-модель сохранена: {local_filename} ({file_size_mb:.2f} МБ)")
except Exception as e:
    print(f"[!] Ошибка скачивания модели: {e}")
    sys.exit(1)
