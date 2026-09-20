#!/usr/bin/env python3
import sqlite3
import hashlib
import time
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
CERT_DIR = BASE_DIR / "data/certificates"
CERT_DIR.mkdir(parents=True, exist_ok=True)

def issue_b2b_order(company_name, contact_person, base_price=50000):
    # Генерация уникальной копейки для предотвращения коллизий
    import random
    unique_penny = random.randint(11, 99)
    final_price = base_price + unique_penny
    
    # Расчёт криптографической печати A18 (0+0=1)
    raw_data = f"{company_name}:{contact_person}:{final_price}:{time.time()}"
    seal = "A18-B2B-" + hashlib.sha256(raw_data.encode()).hexdigest()[:8].upper()
    
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO commercial_artifacts (client, price, status, seal, created_at)
            VALUES (?, ?, 'ISSUED_UNPAID', ?, CURRENT_TIMESTAMP)
        """, (f"{company_name} ({contact_person})", final_price, seal))
        order_id = cur.lastrowid
        conn.commit()
        
    print(f"==================================================")
    print(f"[*] СОЗДАН B2B ОРДЕР #{order_id}")
    print(f"[*] КОМПАНИЯ : {company_name}")
    print(f"[*] СУММА    : {final_price} KZT")
    print(f"[*] ПЕЧАТЬ   : {seal}")
    print(f"[*] НАЗНАЧЕНИЕ: Перевод на Kaspi c суммой {final_price} KZT")
    print(f"==================================================")
    return order_id, final_price, seal

if __name__ == "__main__":
    import sys
    company = sys.argv[1] if len(sys.argv) > 1 else "TOO Sovereign Business"
    contact = sys.argv[2] if len(sys.argv) > 2 else "Директор"
    issue_b2b_order(company, contact)
