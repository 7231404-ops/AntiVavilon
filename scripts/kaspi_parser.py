#!/usr/bin/env python3
import os
import json
import sqlite3
import urllib.request
import subprocess
import time
from datetime import datetime

DB_PATH = os.path.expanduser("~/AntiVavilon/data/kaspi_monitor.db")
CITY_ID = "391010000"  # Костанай (750000000 — Алматы)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": "https://kaspi.kz",
    "Referer": "https://kaspi.kz/shop/",
    "x-ks-city": CITY_ID
}

def fetch_kaspi_offers(sku, city_id=CITY_ID):
    url = f"https://kaspi.kz/yml/offer-view/offers/{sku}"
    payload = json.dumps({
        "cityId": city_id,
        "id": str(sku),
        "limit": 5,
        "page": 0,
        "sort": True
    }).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers=HEADERS, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            offers = data.get("offers", [])
            if not offers:
                return None, None
            # Первый оффер — самый дешевый на витрине
            best_offer = offers[0]
            return best_offer.get("price"), best_offer.get("merchantName")
    except Exception as e:
        print(f"⚠️ Ошибка запроса по SKU {sku}: {e}")
        return None, None

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT sku, title, my_price, competitor_min_price FROM products")
    products = cursor.fetchall()

    print(f"🔍 Запуск парсинга Kaspi [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]...")

    updated_count = 0
    for sku, title, my_price, old_comp_price in products:
        clean_sku = sku.replace("SKU-", "")
        # Пропускаем искусственные 4-значные демо-номера
        if len(clean_sku) < 6 or not clean_sku.isdigit():
            continue

        print(f"📡 Опрос Kaspi по артикулу: {clean_sku} ({title})...")
        min_price, seller = fetch_kaspi_offers(clean_sku)

        if min_price:
            print(f"   ↳ Реальная цена рынка: {min_price:,} ₸ │ Топ-продавец: {seller}")
            cursor.execute('''
                UPDATE products
                SET competitor_min_price = ?, updated_at = ?
                WHERE sku = ?
            ''', (min_price, datetime.now().isoformat(), sku))
            updated_count += 1
        else:
            print(f"   ↳ Предложений не найдено")

        time.sleep(2)

    conn.commit()
    conn.close()

    print(f"✅ База обновлена. Обработано боевых позиций: {updated_count}")

    # Пересчёт маржи и генерация свежего Excel
    subprocess.run(["python3", os.path.expanduser("~/AntiVavilon/scripts/kaspi_monitor.py")])

if __name__ == "__main__":
    main()
