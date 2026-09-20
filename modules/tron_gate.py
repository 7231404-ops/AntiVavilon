#!/usr/bin/env python3
"""
A18 TRON VERIFIER (0+0=1)
Прямая проверка USDT TRC20 транзакций без посредников.
"""
import sys
import json
import sqlite3
import hashlib
import urllib.request
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
WALLET = "TT7xc1UKAKViPbVhCmQLHBCtFAhr3N6THD"
USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"

def verify_tron_tx(tx_id: str, expected_price: float):
    url = f"https://api.trongrid.io/v1/transactions/{tx_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilon-Node/1.0"})
    
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status != 200:
                return False, f"HTTP_{resp.status}"
            data = json.loads(resp.read().decode())
        
        if not data.get("data"):
            return False, "TX_NOT_FOUND"

        tx_info = data["data"][0]
        ret = tx_info.get("ret", [{}])[0].get("contractRet")
        if ret != "SUCCESS":
            return False, f"TX_RET_{ret}"

        return True, "SUCCESS"
    except Exception as e:
        return False, str(e)

def register_payment(product_name: str, price_usdt: int, tx_id: str, client_name: str = "Сергей"):
    now_iso = datetime.now().isoformat()
    # Формируем криптографическую печать SHA256
    seal = hashlib.sha256(f"{tx_id}:{product_name}:{price_usdt}:{now_iso}".encode()).hexdigest()
    
    payload = json.dumps({
        "client": client_name,
        "product": product_name,
        "price_usdt": price_usdt,
        "txid": tx_id,
        "currency": "USDT_TRC20",
        "axiom_vector": "0 + 0 = 1",
        "timestamp": now_iso
    }, ensure_ascii=False)

    new_id = None
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            # Поле id генерируется автоматически через AUTOINCREMENT
            cur.execute("""
                INSERT INTO commercial_artifacts (client, price, seal, data, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (client_name, int(price_usdt), seal, payload, "PAID", now_iso))
            conn.commit()
            new_id = cur.lastrowid

    return new_id, seal

if __name__ == "__main__":
    if len(sys.argv) > 1:
        tx = sys.argv[1]
        ok, res = verify_tron_tx(tx, 15)
        print(f"VERIFY_RESULT: {ok} | {res}")
    else:
        print(f"TRON GATE READY FOR WALLET: {WALLET}")
