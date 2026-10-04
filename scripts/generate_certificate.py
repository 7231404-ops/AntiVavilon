from render_certificate import render_svg
import sys
import os
import sqlite3
import hashlib
import json
from datetime import datetime

# Славянская буквица: числовые соответствия
BUKVICA_MAP = {
    'А': 1, 'Б': 0, 'В': 2, 'Г': 3, 'Д': 4, 'Е': 5, 'Ж': 0, 'Ѕ': 6, 'З': 7,
    'И': 8, 'І': 10, 'К': 20, 'Л': 30, 'М': 40, 'Н': 50, 'О': 70, 'П': 80,
    'Р': 100, 'С': 200, 'Т': 300, 'У': 400, 'Ф': 500, 'Х': 600, 'Ѿ': 700,
    'Ц': 900, 'Ч': 90, 'Ш': 0, 'Щ': 0, 'Ъ': 0, 'Ы': 0, 'Ь': 0, 'Ю': 0, 'Я': 0
}

# Резервная кириллическая матрица для современных букв
FALLBACK_MAP = {
    'А': 1, 'Б': 2, 'В': 3, 'Г': 4, 'Д': 5, 'Е': 6, 'Ё': 7, 'Ж': 8, 'З': 9,
    'И': 1, 'Й': 2, 'К': 3, 'Л': 4, 'М': 5, 'Н': 6, 'О': 7, 'П': 8, 'Р': 9,
    'С': 1, 'Т': 2, 'У': 3, 'Ф': 4, 'Х': 5, 'Ц': 6, 'Ч': 7, 'Ш': 8, 'Щ': 9,
    'Ъ': 1, 'Ы': 2, 'Ь': 3, 'Э': 4, 'Ю': 5, 'Я': 6
}

def calculate_matrix_root(text: str) -> tuple:
    clean_text = "".join([c for c in text.upper() if c.isalpha()])
    total_weight = 0
    vowels_weight = 0
    consonants_weight = 0
    vowels = "АЕЁИОУЫЭЮЯ"

    for char in clean_text:
        w = BUKVICA_MAP.get(char, FALLBACK_MAP.get(char, 1))
        total_weight += w
        if char in vowels:
            vowels_weight += w
        else:
            consonants_weight += w

    # Редукция до однозначного числового корня с аксиомой 0+0=1
    def reduce_sum(val: int) -> int:
        while val > 9:
            val = sum(int(d) for d in str(val))
        return 1 if val == 0 else val

    root = reduce_sum(total_weight)
    v_root = reduce_sum(vowels_weight)
    c_root = reduce_sum(consonants_weight)

    return root, total_weight, v_root, c_root

def issue_artifact_passport(name: str, birth_date: str = "НЕДОКУМЕНТИРОВАНО"):
    root, weight, v_root, c_root = calculate_matrix_root(name)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    order_id = f"TCH20-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # Конкатенация для криптографической пломбы SHA-256
    raw_payload = f"{order_id}|{name}|{birth_date}|ROOT:{root}|WEIGHT:{weight}|432Hz|0+0=1|KZ-CC-395"
    sha_seal = hashlib.sha256(raw_payload.encode('utf-8')).hexdigest().upper()

    passport_data = {
        "order_id": order_id,
        "client_name": name,
        "birth_date": birth_date,
        "matrix_root": root,
        "total_weight": weight,
        "harmonic_roots": {
            "vowels_root": v_root,
            "consonants_root": c_root
        },
        "frequency_basis": "432 Hz",
        "computation_axiom": "0 + 0 = 1",
        "sha256_seal": sha_seal,
        "legal_basis": "Информационная услуга по ст. 395 ГК РК",
        "issued_at": now_str,
        "node": "TCH-20 [КОСТАНАЙ]"
    }

    # 1. Запись в SQLite antivavilon.db
    db_path = os.path.expanduser("~/AntiVavilon/antivavilon.db")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS certificates (
            order_id TEXT PRIMARY KEY,
            client_name TEXT,
            matrix_root INTEGER,
            total_weight INTEGER,
            sha_seal TEXT,
            issued_at TEXT,
            status TEXT
        )
    """)
    cur.execute("""
        INSERT OR REPLACE INTO certificates (order_id, client_name, matrix_root, total_weight, sha_seal, issued_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (order_id, name, root, weight, sha_seal, now_str, "ISSUED_CONFIRMED"))
    conn.commit()
    conn.close()

    # 2. Выгрузка JSON-паспорта
    certs_dir = os.path.expanduser("~/AntiVavilon/data/certificates")
    os.makedirs(certs_dir, exist_ok=True)
    json_path = os.path.join(certs_dir, f"{order_id}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(passport_data, f, ensure_ascii=False, indent=2)

    print(f"[+] Сертификат {order_id} зарегистрирован в SQLite")
    print(f"[+] Паспорт JSON сохранен: {json_path}")
    render_svg(json_path)
    print(f"[+] Корень матрицы: {root} (Вес: {weight}, Гласные: {v_root}, Согласные: {c_root})")
    print(f"[+] Пломба SHA-256: {sha_seal}")

if __name__ == "__main__":
    client = sys.argv[1] if len(sys.argv) > 1 else "БЕГАЛИ"
    bdate = sys.argv[2] if len(sys.argv) > 2 else "1990-01-01"
    issue_artifact_passport(client, bdate)
