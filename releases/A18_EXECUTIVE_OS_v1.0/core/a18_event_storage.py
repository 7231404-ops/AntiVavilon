#!/usr/bin/env python3

"""
A18.SYSTEMS
Event Storage v1.0

Append-Only Event Store.
Enterprise event memory layer.
"""

import sqlite3
import json
import time
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional


DB_PATH = "data/a18_events.db"


class A18EventStorage:

    def __init__(self, db_path=DB_PATH):

        self.db_path = db_path

        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._init_db()


    def _connection(self):

        conn = sqlite3.connect(
            self.db_path
        )

        conn.row_factory = sqlite3.Row

        return conn


    def _init_db(self):

        with self._connection() as conn:

            conn.execute("""
            CREATE TABLE IF NOT EXISTS a18_events (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                event_id TEXT UNIQUE NOT NULL,

                event_type TEXT NOT NULL,

                aggregate_id TEXT NOT NULL,

                payload TEXT NOT NULL,

                meta TEXT,

                created_at REAL NOT NULL

            )
            """)

            conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_event_type
            ON a18_events(event_type)
            """)

            conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_aggregate
            ON a18_events(aggregate_id)
            """)


    def append_event(
        self,
        event_type: str,
        aggregate_id: str,
        payload: Dict[str, Any],
        meta: Optional[Dict[str, Any]]=None
    ):

        event_id = str(uuid.uuid4())

        with self._connection() as conn:

            cursor = conn.execute(
                """
                INSERT INTO a18_events
                (
                    event_id,
                    event_type,
                    aggregate_id,
                    payload,
                    meta,
                    created_at
                )

                VALUES (?, ?, ?, ?, ?, ?)
                """,

                (
                    event_id,
                    event_type,
                    aggregate_id,
                    json.dumps(
                        payload,
                        ensure_ascii=False
                    ),
                    json.dumps(
                        meta or {},
                        ensure_ascii=False
                    ),
                    time.time()
                )
            )

            return cursor.lastrowid


    def get_events(
        self,
        aggregate_id
    ) -> List[Dict[str,Any]]:

        with self._connection() as conn:

            rows = conn.execute(
                """
                SELECT *
                FROM a18_events
                WHERE aggregate_id=?
                ORDER BY id ASC
                """,
                (aggregate_id,)
            ).fetchall()


            return [
                dict(row)
                for row in rows
            ]



if __name__ == "__main__":


    print("\n=== A18 EVENT STORAGE v1.0 ===\n")


    storage = A18EventStorage()


    event_id = storage.append_event(

        "EXECUTIVE_AUDIT_LOGGED",

        "AUDIT-2026-001",

        {
            "enterprise":
                "КТЖ ТЧЭ-20",

            "loss_category":
                "Неэффективные процессы",

            "estimated_effect":
                "15 000 000 ₸",

            "status":
                "DETECTED"
        },

        {
            "source":
                "A18_EXECUTIVE_AUDIT"
        }
    )


    print(
        f"EVENT ID: {event_id}"
    )


    events = storage.get_events(
        "AUDIT-2026-001"
    )


    print(
        f"EVENT COUNT: {len(events)}"
    )


    print(
        json.dumps(
            events[0],
            ensure_ascii=False,
            indent=4
        )
    )
