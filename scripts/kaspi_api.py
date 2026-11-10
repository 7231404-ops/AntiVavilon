import requests
import json
import csv

# Эндпоинты мобильного API Kaspi (могут меняться, но часто работают)
API_URLS = [
    "https://kaspi.kz/yml/product-view/pl/results?text=чехлы%20на%20iphone&page=0",
    "https://kaspi.kz/shop/api/v2/products?text=чехлы%20на%20iphone&page=0",
    "https://kaspi.kz/yml/product-view/pl/filters?text=чехлы%20на%20iphone"
]

HEADERS = {
    "User-Agent": "Kaspi.kz/4.0 (Android 13; SM-G998B)",
    "Accept": "application/json",
    "Accept-Language": "ru-RU",
    "Content-Type": "application/json"
}

def try_api():
    for url in API_URLS:
        print(f"[*] Пробую: {url}")
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            print(f"    Статус: {r.status_code}, Размер: {len(r.text)} байт")
            
            if r.status_code == 200 and len(r.text) > 100:
                try:
                    data = r.json()
                    print(f"[✅] УСПЕХ! Получен JSON.")
                    with open("kaspi_api_response.json", "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    print(f"[*] Сохранено в kaspi_api_response.json")
                    return True
                except json.JSONDecodeError:
                    print(f"[!] Ответ не JSON. Возможно, это HTML или ошибка.")
        except Exception as e:
            print(f"[!] Ошибка: {e}")
    return False

if __name__ == "__main__":
    print("=== KASPI API TEST ===")
    if try_api():
        print("\nТеперь нужно распарсить JSON. Пришли мне первые 1000 символов из kaspi_api_response.json:")
        print("Команда: head -c 1000 kaspi_api_response.json")
    else:
        print("\n[!] API не отвечает. Kaspi блокирует всё.")
