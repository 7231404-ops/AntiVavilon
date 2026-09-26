import pytest
import sqlite3
from pathlib import Path
from core.act_generator import ActGenerationBlocked

def make_two_phase_db(path):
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
        INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage, evidence_ref)
        VALUES ('ORD-2PHASE-001', 'CLIENT-2PHASE', 'TCH20_SERVICE', 95000.0, 'PROVENANCE_VERIFIED', 'TX-2PHASE-01')
    """)

    ev_id = conn.execute("""
        INSERT INTO evidence_records (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
        VALUES ('ORD-2PHASE-001', 'TX-2PHASE-01', 'test_verifier', 'bank_statement', 95000.0)
        RETURNING id
    """).fetchone()["id"]

    conn.execute("""
        INSERT INTO provenance_records (order_id, evidence_id, provenance_type, provenance_ref, verifier)
        VALUES ('ORD-2PHASE-001', ?, 'BANK', 'REF-2PHASE-01', 'test_verifier')
    """, (ev_id,))

    conn.commit()
    conn.close()

def test_prepare_act_supports_provenance_verified_stage(tmp_path, monkeypatch):
    """Подтверждает, что prepare_act_payload умеет собирать реквизиты
    НА СТАДИИ PROVENANCE_VERIFIED без предварительного перевода в PAID."""
    db_path = tmp_path / "two_phase.db"
    make_two_phase_db(db_path)

    import core.db
    import core.act_generator

    def isolated_conn():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(core.db, "get_conn", isolated_conn)
    monkeypatch.setattr(core.act_generator, "get_conn", isolated_conn)

    trusted_gold_result = {
        "gold_status": "TRUSTED_GOLD_ESTABLISHED",
        "signature_verified": True,
        "transaction_id": "TX-2PHASE-01",
        "trusted_payload_hash": "HASH-2PHASE-01"
    }

    # Проверяем наличие метода prepare_act_payload
    assert hasattr(core.act_generator, "prepare_act_payload"), "Модуль core.act_generator должен экспортировать prepare_act_payload"

    payload = core.act_generator.prepare_act_payload("ORD-2PHASE-001", trusted_gold_result, tmp_dir=tmp_path)

    assert payload["order_id"] == "ORD-2PHASE-001"
    assert payload["amount_kzt"] == 95000.0
    assert "act_hash" in payload
    assert Path(payload["tmp_file_path"]).exists()
