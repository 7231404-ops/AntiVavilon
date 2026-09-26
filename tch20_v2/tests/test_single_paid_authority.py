import sqlite3
import pytest

from core.evidence_gate import StateMachine, EvidenceGateViolation


def test_close_paid_requires_trusted_gold(monkeypatch, tmp_path):
    db_file = tmp_path / "paid_authority.db"

    conn = sqlite3.connect(db_file)
    conn.execute("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            stage TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            client_id TEXT NOT NULL,
            evidence_ref TEXT,
            updated_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE provenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            evidence_id INTEGER,
            provenance_type TEXT,
            provenance_ref TEXT,
            provenance_hash TEXT,
            verifier TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            old_stage TEXT,
            new_stage TEXT,
            actor TEXT,
            reason TEXT
        )
    """)

    conn.execute("""
        INSERT INTO orders
        (order_id, stage, amount_kzt, client_id, evidence_ref)
        VALUES
        ('ORD-AUTH-001', 'PROVENANCE_VERIFIED', 100000, 'CLIENT-1', 'EV-1')
    """)

    conn.execute("""
        INSERT INTO provenance_records
        (order_id, provenance_hash, verifier)
        VALUES
        ('ORD-AUTH-001', 'PROV-HASH', 'system')
    """)

    conn.commit()
    conn.close()

    def get_conn():
        c = sqlite3.connect(db_file)
        c.row_factory = sqlite3.Row
        return c

    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    # Future invariant:
    # PAID must require an explicit TrustedGold result.
    with pytest.raises(TypeError):
        StateMachine.close_paid(
            "ORD-AUTH-001",
            verifier="chief_treasurer",
        )
