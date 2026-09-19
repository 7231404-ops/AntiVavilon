"""A18 ARTIFACT ISSUER: WAL STORAGE & MONETIZATION"""
import sqlite3
import hashlib
import json
from datetime import datetime
from pathlib import Path
from .slavic_engine import SlavicMatrixEngine

DB_PATH = Path.home() / "AntiVavilon" / "antivavilon.db"

class ArtifactIssuer:
    def __init__(self):
        self.engine = SlavicMatrixEngine()

    def issue_passport(self, client_name: str, price_kzt: int = 5000) -> dict:
        analysis = self.engine.analyze_word(client_name)
        timestamp = datetime.utcnow().isoformat()
        seal_raw = f"{client_name}_{analysis['raw_sum']}_{timestamp}_0+0=1"
        seal_hash = hashlib.sha256(seal_raw.encode()).hexdigest()

        order_data = {
            "client": client_name,
            "price": price_kzt,
            "timestamp": timestamp,
            "analysis": analysis,
            "seal": seal_hash,
            "status": "ISSUED_UNPAID"
        }

        if DB_PATH.exists():
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS commercial_artifacts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        client TEXT,
                        price INTEGER,
                        seal TEXT UNIQUE,
                        data JSON,
                        status TEXT,
                        created_at TEXT
                    )
                """)
                conn.execute("""
                    INSERT INTO commercial_artifacts (client, price, seal, data, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (client_name, price_kzt, seal_hash, json.dumps(order_data, ensure_ascii=False), "ISSUED_UNPAID", timestamp))
                conn.commit()

        return order_data
