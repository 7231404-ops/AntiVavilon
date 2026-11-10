import requests
from curl_cffi import requests as cffi_requests
import re
import datetime
import csv
import os

PRODUCTS = [
    {"name": "Товар 1", "url": "https://l.kaspi.kz/shop/5owULyj7dwZKrFR?sessionId=7fadf767-2d4c-41ed-bbb7-c880f0a4a0661792657778"}
]
OUTPUT_FILE = "kaspi_prices_jina.csv"

def resolve_short_url(short_url):
    print(f"[*] Разворачиваю ссылку...", flush=True)
    try:
        r = cffi_requests.get(short_url, impersonate="chrome110", allow_redirects=True, timeout=15)
        print(f"    [i] Реальный URL: {r.url[:60]}...", flush=True)
        return r.url
    except Exception as e:
        print(f"[!] Ошибка редиректа: {e}", flush=True)
        return None

def get_price_via_jina(long_url):
    jina_url = f"https://r.jina.ai/{long_url}"
    print(f"[*] Отправляю в Jina AI (с ожиданием цены)...", flush=True)
    
    # ГЛАВНЫЕ ЗАГОЛОВКИ: просим Jina подождать, пока не появится блок .item__price
    headers = {
        "User-Agent": "Mozilla/5.0",
        "X-Wait-For-Selector": ".item__price", # Ждем этот блок
        "X-Target-Selector": ".item__price",   # Возвращаем только его (чтобы не парсить весь мусор)
        "X-Timeout": "10"                      # Ждем максимум 10 секунд
    }
    
    try:
        r = requests.get(jina_url, headers=headers, timeout=50)
        
        if r.status_code == 200:
            text = r.text
            print(f"    [i] Jina вернула: {text[:200]}...", flush=True)
            
            # Извлекаем все цифры из ответа (если Jina вернула только блок цены)
            # Например, "279 500 ₸" или просто "279500"
            numbers = re.findall(r'\d+', text.replace(' ', '').replace('\xa0', ''))
            if numbers:
                # Берем самое большое число (обычно это цена)
                price = max([int(n) for n in numbers if len(n) > 3])
                return price
                
            # Если не сработало, сохраняем для отладки
            with open("jina_debug.txt", "w", encoding="utf-8") as f:
                f.write(text)
            print("    [!] Цена не найдена даже с ожиданием. Сохранил в jina_debug.txt", flush=True)
            return None
        else:
            print(f"    [!] Ошибка Jina: {r.status_code}", flush=True)
            return None
    except Exception as e:
        print(f"[!] Ошибка запроса к Jina: {e}", flush=True)
        return None

def main():
    print("=== KASPI MONITOR ===", flush=True)
    file_exists = os.path.isfile(OUTPUT_FILE)
    
    for p in PRODUCTS:
        real_url = resolve_short_url(p["url"])
        if real_url:
            price = get_price_via_jina(real_url)
            if price:
                print(f"✅ УСПЕХ: {p['name']} = {price:,} KZT".replace(',', ' '), flush=True)
                with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    if not file_exists:
                        w.writerow(["Timestamp", "Product", "URL", "Price"])
                        file_exists = True
                    w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), p["name"], real_url, price])
            else:
                print(f"❌ Не удалось получить цену.", flush=True)
        
    print("=== ЗАВЕРШЕНО ===", flush=True)

if __name__ == "__main__":
    main()
