#!/usr/bin/env python3
import os, sys, json, urllib.request

TOKEN = os.environ.get("ZENO_TOKEN", "")
OUT_DIR = os.path.expanduser("~/AntiVavilon/data/zeno_evacuation")
os.makedirs(OUT_DIR, exist_ok=True)

if not TOKEN:
    print("⚠️ Ошибка: ZENO_TOKEN не задан. Экспортируйте токен: export ZENO_TOKEN='ваш_токен'")
    sys.exit(1)

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "User-Agent": "AntiVavilon-Evacuator/1.0",
    "Content-Type": "application/json"
}

def fetch_api(endpoint):
    url = f"https://api.zeno.fm/{endpoint.lstrip('/')}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        print(f"[-] Ошибка запроса к {endpoint}: {e}")
        return None

print("📡 [1/3] Запрос списка станций и метаданных...")
stations = fetch_api("stations") or fetch_api("users/me/stations")

if stations:
    with open(f"{OUT_DIR}/stations_meta.json", "w", encoding="utf-8") as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)
    print("✅ Метаданные сохранены в stations_meta.json")
else:
    print("[-] Не удалось получить станции, проверьте токен.")

