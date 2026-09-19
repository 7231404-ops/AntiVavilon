import sqlite3
from pathlib import Path
from .logger import logger

DB_PATH = Path.home() / "AntiVavilon" / "antivavilon.db"

def mark_paid(seal: str, db_path=None) -> bool:
    target_db = db_path or DB_PATH
    with sqlite3.connect(target_db) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE commercial_artifacts SET status='PAID' WHERE seal=?", (seal,))
        if cursor.rowcount == 0:
            logger.warning(f"ORDER_NOT_FOUND | seal={seal}")
            return False
        conn.commit()
        logger.info(f"ORDER_PAID | seal={seal[:16]}")
        return True
