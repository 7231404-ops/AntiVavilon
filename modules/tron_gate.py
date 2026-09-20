import os
import hashlib
import time
import psycopg2

# Матрица суверенных артефактов AntiVavilon (0+0=1)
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

TRON_RECEIVER_WALLET = os.environ.get("TRON_RECEIVER_WALLET", "TT7xc1UKAKViPbVhCmQLHBCtFAhr3N6THD")

def get_db_connection():
    return psycopg2.connect(
        dbname=os.environ.get("POSTGRES_DB", "postgres"),
        user=os.environ.get("POSTGRES_USER", "postgres"),
        host="127.0.0.1",
        port=5432
    )

def register_payment(product_name, amount, tx_hash, client_name="Сергей Петрович"):
    """
    Регистрирует платёж, проверяет соответствие каталогу и генерирует суверенный ключ доступа.
    """
    if product_name in CATALOG:
        expected_price = CATALOG[product_name]["price"]
        if float(amount) < float(expected_price):
            raise ValueError(f"Недостаточная сумма: требуется {expected_price} USDT, получено {amount}")
    
    timestamp = int(time.time())
    raw_seal = f"{product_name}:{amount}:{tx_hash}:{timestamp}:0+0=1"
    seal = hashlib.sha256(raw_seal.encode("utf-8")).hexdigest()
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS commercial_artifacts (
            id SERIAL PRIMARY KEY,
            artifact_name VARCHAR(128) NOT NULL,
            price_usdt NUMERIC(10, 2) NOT NULL,
            tx_hash VARCHAR(128) UNIQUE NOT NULL,
            client_name VARCHAR(128) NOT NULL,
            seal VARCHAR(64) NOT NULL,
            created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    cur.execute("""
        INSERT INTO commercial_artifacts (artifact_name, price_usdt, tx_hash, client_name, seal)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (tx_hash) DO UPDATE SET seal = EXCLUDED.seal
        RETURNING id;
    """, (product_name, amount, tx_hash, client_name, seal))
    
    row_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    
    return row_id, seal

def get_catalog():
    return CATALOG
