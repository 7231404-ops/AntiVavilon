#!/usr/bin/env python3
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "mustang_depot.db"

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL,
    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS acts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    act_number TEXT NOT NULL UNIQUE,
    act_date TEXT NOT NULL,
    operation_type TEXT NOT NULL,
    counterparty TEXT NOT NULL DEFAULT '',
    product TEXT NOT NULL DEFAULT '',
    quantity REAL NOT NULL DEFAULT 0,
    unit TEXT NOT NULL DEFAULT 'л',
    amount REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'active', 'closed', 'cancelled')),
    source_file TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_acts_date
ON acts(act_date);

CREATE INDEX IF NOT EXISTS idx_acts_status
ON acts(status);

CREATE INDEX IF NOT EXISTS idx_acts_operation
ON acts(operation_type);

CREATE TABLE IF NOT EXISTS event_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    entity_type TEXT NOT NULL DEFAULT '',
    entity_id INTEGER,
    details TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

def connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize():
    with connect() as conn:
        conn.executescript(SCHEMA)
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM schema_version"
        ).fetchone()
        if row["total"] == 0:
            conn.execute(
                "INSERT INTO schema_version(version) VALUES (1)"
            )
            conn.execute(
                """
                INSERT INTO event_log(event_type, entity_type, details)
                VALUES (
                    'database_initialized',
                    'system',
                    'Mustang Core v20.1'
                )
                """
            )

def status():
    with connect() as conn:
        acts = conn.execute(
            "SELECT COUNT(*) AS total FROM acts"
        ).fetchone()["total"]
        events = conn.execute(
            "SELECT COUNT(*) AS total FROM event_log"
        ).fetchone()["total"]
        version = conn.execute(
            "SELECT MAX(version) AS version FROM schema_version"
        ).fetchone()["version"]
    return version, acts, events

if __name__ == "__main__":
    initialize()
    version, acts, events = status()
    print("✅ Mustang DB готова")
    print(f"Путь: {DB_PATH}")
    print(f"Версия схемы: {version}")
    print(f"Актов: {acts}")
    print(f"Событий: {events}")
