import requests
from bs4 import BeautifulSoup
import csv

URL = "https://kaspi.kz/shop/search/?text=чехлы%20на%20iphone"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
OUTPUT = "kaspi_sellers.csv"

print("[*] Загружаю Kaspi...")
try:
    r = requests.get(URL, headers=HEADERS, timeout=10)
    print(f"[*] Статус ответа: {r.status_code}")
    soup = BeautifulSoup(r.text, 'html.parser')
    
    links = soup.find_all('a', href=lambda x: x and '/shop/seller/' in x)
    sellers = []
    for link in links:
        name = link.get_text(strip=True)
        url = "https://kaspi.kz" + link['href']
        if name and url not in [s['Ссылка'] for s in sellers]:
            sellers.append({"Магазин": name, "Ссылка": url})
            
    if sellers:
        with open(OUTPUT, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=["Магазин", "Ссылка"])
            w.writeheader()
            w.writerows(sellers)
        print(f"[✅] Найдено {len(sellers)} магазинов. Сохранено в {OUTPUT}")
    else:
        print("[!] Магазины не найдены.")
        print(f"[*] Размер HTML: {len(r.text)} байт")
except Exception as e:
    print(f"[!] Ошибка: {e}")
