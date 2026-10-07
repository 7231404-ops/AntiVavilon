#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import hashlib
import json

from pathlib import Path
from datetime import datetime

DB_PATH = Path.home() / "AntiVavilon/core/state.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row

    return conn


def init_schema():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                processed INTEGER DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_pending
            ON events(topic, processed)
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_chain (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                prev_hash TEXT NOT NULL,
                entry_type TEXT NOT NULL,
                details TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                hash TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS published_events (
                event_hash TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                published_at TEXT NOT NULL,
                target TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                task_name TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT,
                result TEXT,
                retries INTEGER DEFAULT 0,
                updated_at TEXT NOT NULL
            )
        """)


def record_audit(entry_type: str, details: dict) -> str:
    init_schema()

    now = datetime.utcnow().isoformat()

    raw_details = json.dumps(
        details,
        ensure_ascii=False,
        sort_keys=True
    )

    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute("""
            SELECT hash
            FROM audit_chain
            ORDER BY seq DESC
            LIMIT 1
        """)

        row = cur.fetchone()

        prev_hash = (
            row["hash"]
            if row
            else "GENESIS_CITADEL_A18_KOSTANAY"
        )

        block = f"{prev_hash}|{entry_type}|{raw_details}|{now}"

        entry_hash = hashlib.sha256(
            block.encode("utf-8")
        ).hexdigest()

        cur.execute("""
            INSERT INTO audit_chain
            (
                prev_hash,
                entry_type,
                details,
                timestamp,
                hash
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            prev_hash,
            entry_type,
            raw_details,
            now,
            entry_hash
        ))

    return entry_hash


def publish(topic: str, payload: dict) -> int:
    init_schema()

    now = datetime.utcnow().isoformat()

    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO events
            (
                topic,
                payload,
                created_at,
                processed
            )
            VALUES (?, ?, ?, 0)
        """, (
            topic,
            json.dumps(payload, ensure_ascii=False),
            now
        ))

        event_id = cur.lastrowid

    record_audit(
        "EVENT_PUBLISHED",
        {
            "event_id": event_id,
            "topic": topic
        }
    )

    return event_id


def get_pending(topic=None):
    init_schema()

    with get_connection() as conn:
        cur = conn.cursor()

        if topic:
            cur.execute("""
                SELECT
                    id,
                    topic,
                    payload,
                    created_at
                FROM events
                WHERE processed = 0
                  AND topic = ?
                ORDER BY id
            """, (topic,))
        else:
            cur.execute("""
                SELECT
                    id,
                    topic,
                    payload,
                    created_at
                FROM events
                WHERE processed = 0
                ORDER BY id
            """)

        rows = cur.fetchall()

    result = []

    for row in rows:
        item = dict(row)

        try:
            item["payload"] = json.loads(item["payload"])
        except Exception:
            pass

        result.append(item)

    return result


def ack(event_id):
    with get_connection() as conn:
        conn.execute("""
            UPDATE events
            SET processed = 1
            WHERE id = ?
        """, (event_id,))

    record_audit(
        "EVENT_ACKNOWLEDGED",
        {
            "event_id": event_id
        }
    )

    return True


def create_task(task_id: str, task_name: str, payload=None):
    init_schema()

    now = datetime.utcnow().isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO tasks
            (
                id,
                task_name,
                status,
                payload,
                retries,
                updated_at
            )
            VALUES
            (
                ?,
                ?,
                'created',
                ?,
                0,
                ?
            )
        """, (
            task_id,
            task_name,
            json.dumps(payload or {}, ensure_ascii=False),
            now
        ))

    record_audit(
        "TASK_STATUS_CHANGED",
        {
            "task_id": task_id,
            "status": "created"
        }
    )


def update_task_status(task_id: str,
                       status: str,
                       result: str = ""):
    now = datetime.utcnow().isoformat()

    with get_connection() as conn:
        conn.execute("""
            UPDATE tasks
            SET status = ?,
                result = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            status,
            result,
            now,
            task_id
        ))

    record_audit(
        "TASK_STATUS_CHANGED",
        {
            "task_id": task_id,
            "status": status,
            "result": result[:200]
        }
    )


def is_already_published(event_hash: str) -> bool:
    init_schema()

    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute("""
            SELECT 1
            FROM published_events
            WHERE event_hash = ?
        """, (event_hash,))

        return cur.fetchone() is not None


def mark_as_published(
        event_hash: str,
        topic: str,
        target: str):
    init_schema()

    now = datetime.utcnow().isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO published_events
            (
                event_hash,
                topic,
                published_at,
                target
            )
            VALUES (?, ?, ?, ?)
        """, (
            event_hash,
            topic,
            now,
            target
        ))

    record_audit(
        "PUBLICATION_SAVED",
        {
            "hash": event_hash[:16],
            "topic": topic,
            "target": target
        }
    )


if __name__ == "__main__":
    init_schema()
    print("[+] Core Engine: Схема state.db успешно верифицирована.")
