import os
import sqlite3
import hashlib
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "antivavilon.db"

CATALOG = {
    "resonance_432hz_matrix.wav": {
        "price": 15,
        "title": "Резонансная Матрица 432 Гц // Когерентный тон"
    },
    "anti_babylon_core.glb": {
        "price": 25,
        "title": "3D Суверенное Ядро AntiVavilon Core"
    },
    "sovereign_node_autonomy_pack.tar.gz": {
        "price": 50,
        "title": "Пакет Автономии A18 // Sentinel + Supervision"
    },
    "bukvica_quantum_cipher.bin": {
        "price": 100,
        "title": "Квантовый Шифр Буквицы // Матрица 0+0=1"
    }
}

def register_payment(product_name, amount, tx_hash, client_name="Сергей Петрович"):
    if product_name in CATALOG:
        expected_price = CATALOG[product_name]["price"]
        if float(amount) < float(expected_price):
            raise ValueError(f"Недостаточная сумма: требуется {expected_price} USDT, получено {amount}")

    iso_time = datetime.now().isoformat()
    raw_seal = f"{product_name}:{amount}:{tx_hash}:{iso_time}:0+0=1"
    seal = hashlib.sha256(raw_seal.encode("utf-8")).hexdigest()

    data_payload = {
        "client": client_name,
        "product": product_name,
        "title": CATALOG.get(product_name, {}).get("title", product_name),
        "price": int(amount),
        "tx_hash": tx_hash,
        "timestamp": iso_time,
        "axiom_vector": "0 + 0 = 1",
        "seal": seal,
        "status": "PAID"
    }

    with sqlite3.connect(DB_PATH, timeout=5.0) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO commercial_artifacts (client, price, seal, data, status, created_at)
            VALUES (?, ?, ?, ?, 'PAID', ?);
        """, (client_name, int(amount), seal, json.dumps(data_payload, ensure_ascii=False), iso_time))
        row_id = cur.lastrowid
        conn.commit()

    return row_id, seal

def get_catalog():
    return CATALOG
