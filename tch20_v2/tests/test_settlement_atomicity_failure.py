import sqlite3
from pathlib import Path

import pytest

from core.treasury_controller import TreasuryController


def make_db(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row

    conn.executescript("""
        PRAGMA foreign_keys = ON;

        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            client_id TEXT NOT NULL,
            service_code TEXT NOT NULL,
            amount_kzt REAL NOT NULL CHECK(amount_kzt > 0),
            stage TEXT NOT NULL,
            evidence_ref TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE evidence_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            rrn_or_hash TEXT NOT NULL UNIQUE,
            verifier TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            verified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE provenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL UNIQUE,
            evidence_id INTEGER NOT NULL,
            provenance_type TEXT NOT NULL,
            provenance_ref TEXT NOT NULL,
            verifier TEXT NOT NULL,
            verified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id),
            FOREIGN KEY(evidence_id) REFERENCES evidence_records(id)
        );

        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            old_stage TEXT,
            new_stage TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE closing_acts (
            act_number TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            act_hash TEXT NOT NULL,
            file_path TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );
    """)

    conn.execute("""
        INSERT INTO orders
        (order_id, client_id, service_code, amount_kzt, stage, evidence_ref)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        "ORD-ATOMICITY-001",
        "TEST-ATOMICITY",
        "TCH20_TEST",
        85000.0,
        "PROVENANCE_VERIFIED",
        "TX-ATOMICITY-001",
    ))

    evidence_id = conn.execute("""
        INSERT INTO evidence_records
        (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
        VALUES (?, ?, ?, ?, ?)
        RETURNING id
    """, (
        "ORD-ATOMICITY-001",
        "TX-ATOMICITY-001",
        "test_evidence",
        "bank_statement",
        85000.0,
    )).fetchone()["id"]

    conn.execute("""
        INSERT INTO provenance_records
        (order_id, evidence_id, provenance_type, provenance_ref, verifier)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-ATOMICITY-001",
        evidence_id,
        "BANK",
        "BANK-ATOMICITY-001",
        "test_provenance",
    ))

    conn.execute("""
        INSERT INTO audit_log
        (order_id, old_stage, new_stage, actor, reason)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-ATOMICITY-001",
        "LOCAL_EVIDENCE_VERIFIED",
        "PROVENANCE_VERIFIED",
        "test_setup",
        "Atomicity failure-injection fixture",
    ))

    conn.commit()
    conn.close()

def test_paid_commit_survives_act_generation_failure(tmp_path, monkeypatch):
    db_path = tmp_path / "atomicity.db"
    make_db(db_path)

    # Patch every DB access used by the Treasury path to the isolated DB.
    import core.db
    import core.evidence_gate
    import core.act_generator
    import core.treasury_controller

    def isolated_conn():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(core.db, "get_conn", isolated_conn)
    monkeypatch.setattr(core.evidence_gate, "get_conn", isolated_conn)
    monkeypatch.setattr(core.treasury_controller, "get_conn", isolated_conn)
    monkeypatch.setattr(core.act_generator, "get_conn", isolated_conn)

    # Valid TrustedGold result: this gets us through the authority gate.
    monkeypatch.setattr(
        core.treasury_controller,
        "establish_trusted_gold",
        lambda *args, **kwargs: {
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "signature_verified": True,
            "transaction_id": "TX-ATOMICITY-001",
            "trusted_payload_hash": "TRUSTED-ATOMICITY-001",
        },
    )

    # The critical injection:
    # PAID is committed first, then ACT generation fails.
    def fail_act_generation(*args, **kwargs):
        from core.act_generator import ActGenerationBlocked
        raise ActGenerationBlocked("INJECTED_ACT_GENERATION_FAILURE")

    monkeypatch.setattr(
        core.treasury_controller,
        "generate_signed_act",
        fail_act_generation,
    )

    controller = TreasuryController()

    with pytest.raises(Exception, match="Ошибка выпуска акта после подтверждения оплаты"):
        controller.settle_order(
            order_id="ORD-ATOMICITY-001",
            trusted_evidence_path=Path("evidence/test-trusted-evidence.json"),
            verification_key="ATOMICITY_TEST_KEY",
            treasury_officer="atomicity_test",
        )

    # Read the isolated DB after the failure.
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    order = conn.execute("""
        SELECT stage
        FROM orders
        WHERE order_id = 'ORD-ATOMICITY-001'
    """).fetchone()

    acts = conn.execute("""
        SELECT COUNT(*) AS n
        FROM closing_acts
        WHERE order_id = 'ORD-ATOMICITY-001'
    """).fetchone()

    conn.close()

    print(f"\nFAILURE_INJECTION_STAGE: {order['stage']}")
    print(f"FAILURE_INJECTION_ACT_COUNT: {acts['n']}")
    print("PRODUCTION_DB_TOUCHED: FALSE")

    # These assertions deliberately document the current behavior.
    assert order["stage"] == "PAID"
    assert acts["n"] == 0
