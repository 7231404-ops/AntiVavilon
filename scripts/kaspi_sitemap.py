import requests
from bs4 import BeautifulSoup
import csv

SITEMAP_URL = "https://kaspi.kz/sitemap.xml"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
OUTPUT = "kaspi_sellers_sitemap.csv"

print("[*] Скачиваю sitemap Kaspi...")
try:
    r = requests.get(SITEMAP_URL, headers=HEADERS, timeout=20)
    print(f"[*] Статус ответа: {r.status_code}")
    
    if r.status_code == 200:
        soup = BeautifulSoup(r.text, 'xml')
        urls = soup.find_all('loc')
        
        sellers = []
        for url in urls:
            href = url.text
            if '/shop/seller/' in href:
                # Извлекаем имя из URL (например, /shop/seller/iphone-store -> Iphone Store)
                parts = href.rstrip('/').split('/')
                name = parts[-1].replace('-', ' ').title()
                if name and not any(s['Ссылка'] == href for s in sellers):
                    sellers.append({"Магазин": name, "Ссылка": href})
                    if len(sellers) >= 50:  # Берем первые 50 для теста
                        break
                        
        if sellers:
            with open(OUTPUT, 'w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=["Магазин", "Ссылка"])
                w.writeheader()
                w.writerows(sellers)
            print(f"\n[✅] УСПЕХ! Найдено {len(sellers)} магазинов.")
            print(f"[*] Сохранено в {OUTPUT}")
        else:
            print("[!] В sitemap не найдены ссылки на магазины.")
            print("[*] Первые 500 символов ответа:")
            print(r.text[:500])
    else:
        print("[!] Sitemap недоступен.")
except Exception as e:
    print(f"[!] Ошибка: {e}")
