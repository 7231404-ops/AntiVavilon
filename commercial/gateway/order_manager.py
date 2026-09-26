import sqlite3
from pathlib import Path
from commercial.gateway.logger import logger

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = ROOT_DIR / "antivavilon.db"

def mark_paid(seal_prefix: str) -> bool:
    """
    Переводит артефакт в статус PAID по полной пломбе или ее префиксу (от 8 символов).
    """
    seal_prefix = seal_prefix.strip()
    if not seal_prefix or not DB_PATH.exists():
        return False

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # 1. Ищем ордер по началу хэша
        cursor.execute(
            "SELECT id, client, price, status, seal FROM commercial_artifacts WHERE seal LIKE ? ORDER BY id DESC LIMIT 1",
            (f"{seal_prefix}%",)
        )
        row = cursor.fetchone()
        
        if not row:
            logger.warning(f"MARK_PAID_FAILED | Seal prefix not found: {seal_prefix}")
            return False

        order_id, client, price, status, full_seal = row

        # 2. Обновляем статус
        cursor.execute(
            "UPDATE commercial_artifacts SET status = 'PAID' WHERE id = ?",
            (order_id,)
        )
        conn.commit()

        logger.info(f"ORDER_MARKED_PAID | id={order_id} | client={client} | seal={full_seal[:16]} | price={price}")
        try:
            import os, sys, subprocess
            price_val = f"{int(price)} KZT" if price else "5000 KZT"
            tag_msg = f"INV-{order_id} PAID {price_val} | hash {full_seal[:8]}..."
            script_path = os.path.expanduser("~/AntiVavilon/scripts/push_shift_report.py")
            subprocess.Popen([sys.executable, script_path, tag_msg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        return True

def get_order_by_seal(seal_prefix: str):
    if not DB_PATH.exists():
        return None
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM commercial_artifacts WHERE seal LIKE ? ORDER BY id DESC LIMIT 1",
            (f"{seal_prefix.strip()}%",)
        )
        return cursor.fetchone()
