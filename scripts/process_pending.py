#!/usr/bin/env python3
import sqlite3
import json
from pathlib import Path
from commercial.gateway.logger import logger
from commercial.gateway.order_manager import mark_paid

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "antivavilon.db"

def process_orders():
    if not DB_PATH.exists():
        return

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Получаем заказы, требующие обработки или подтверждения
        cursor.execute("SELECT id, client, price, seal, status FROM commercial_artifacts WHERE status='ISSUED_UNPAID'")
        rows = cursor.fetchall()
        
        if not rows:
            return

        for row in rows:
            order_id, client, price, seal, status = row
            # В автономном режиме проверяется поступление транзакции или ручной апрув
            logger.info(f"PROCESSING_ORDER | id={order_id} | client={client} | seal={seal[:16]}")

if __name__ == "__main__":
    process_orders()
