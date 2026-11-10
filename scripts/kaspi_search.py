import requests
from bs4 import BeautifulSoup
import csv
import time

QUERY = 'site:kaspi.kz/shop/seller/ чехлы на iphone'
URL = f"https://html.duckduckgo.com/html/?q={QUERY}"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
OUTPUT = "kaspi_sellers_search.csv"

print(f"[*] Ищем через DuckDuckGo Lite: {QUERY}")
try:
    r = requests.get(URL, headers=HEADERS, timeout=15)
    print(f"[*] Статус ответа: {r.status_code}")
    soup = BeautifulSoup(r.text, 'html.parser')
    
    sellers = []
    # Ищем результаты поиска
    results = soup.find_all('a', class_='result__url')
    
    for link in results:
        href = link.get('href', '')
        title = link.get_text(strip=True)
        
        if 'kaspi.kz/shop/seller/' in href:
            # Очищаем ссылку от мусора поисковика
            clean_url = href.split('&')[0] if '&' in href else href
            if clean_url.startswith('//'):
                clean_url = 'https:' + clean_url
            
            if not any(s['Ссылка'] == clean_url for s in sellers):
                sellers.append({"Магазин": title, "Ссылка": clean_url})
                print(f"[+] {title}")

    if sellers:
        with open(OUTPUT, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=["Магазин", "Ссылка"])
            w.writeheader()
            w.writerows(sellers)
        print(f"\n[✅] Найдено {len(sellers)} магазинов. Сохранено в {OUTPUT}")
    else:
        print("[!] Магазины не найдены. Возможно, поисковик изменил верстку.")
        
except Exception as e:
    print(f"[!] Ошибка: {e}")
