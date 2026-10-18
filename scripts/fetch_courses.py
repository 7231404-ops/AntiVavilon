import json
import urllib.parse
import urllib.request
import sys

# Вставьте ваш ключ SerpApi
API_KEY = "ВАШ_SERPAPI_KEY"

if API_KEY == "ВАШ_SERPAPI_KEY":
    print("[!] Укажите реальный ключ SerpApi в переменной API_KEY")
    sys.exit(1)

query = "machine learning online course"

params = {
    "engine": "google",
    "q": query,
    "hl": "ru",
    "gl": "kz",
    "api_key": API_KEY,
}

url = f"https://serpapi.com/search.json?{urllib.parse.urlencode(params)}"
req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilon-Harvester/1.0"})

try:
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode("utf-8"))

    courses = data.get("courses", [])
    if not courses:
        print("Курсы не найдены или выдача не содержит блока courses.")
    for item in courses[:5]:
        title = item.get("title", "Без названия")
        institution = item.get("institution", "Не указано")
        price = item.get("price", "Цена не указана")
        link = item.get("link", "")
        print(f"[{institution}] {title} | {price} -> {link}")
except Exception as e:
    print(f"Ошибка запроса: {e}")
