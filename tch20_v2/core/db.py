import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "data" / "tch20_ledger.db"

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_schema():
    with get_conn() as conn:
        conn.executescript("""
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            client_id TEXT NOT NULL,
            service_code TEXT NOT NULL,
            amount_kzt REAL NOT NULL CHECK(amount_kzt > 0),
            stage TEXT NOT NULL CHECK(stage IN (
                'INVOICE_ISSUED',
                'PAYMENT_PENDING_VERIFICATION',
                'LOCAL_EVIDENCE_VERIFIED',
                'PROVENANCE_VERIFIED',
                'PAID',
                'CANCELLED'
            )),
            evidence_ref TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS evidence_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            rrn_or_hash TEXT NOT NULL UNIQUE,
            verifier TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            verified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            old_stage TEXT,
            new_stage TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TRIGGER IF NOT EXISTS trg_prevent_direct_insert_paid
        BEFORE INSERT ON orders
        FOR EACH ROW
        WHEN NEW.stage = 'PAID'
        BEGIN
            SELECT RAISE(ABORT, 'INVARIANT_VIOLATION: direct insert into PAID stage is strictly forbidden');
        END;

        CREATE TRIGGER IF NOT EXISTS trg_enforce_provenance_before_paid
        BEFORE UPDATE OF stage ON orders
        FOR EACH ROW
        WHEN NEW.stage = 'PAID' AND OLD.stage != 'PROVENANCE_VERIFIED'
        BEGIN
            SELECT RAISE(ABORT, 'INVARIANT_VIOLATION: order cannot transition to PAID without PROVENANCE_VERIFIED');
        END;
        """)

if __name__ == "__main__":
    init_schema()
    print("OK: tch20_ledger.db initialized")
