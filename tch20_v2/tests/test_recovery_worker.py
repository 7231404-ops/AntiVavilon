import sqlite3
import pytest
from pathlib import Path
from core.db import init_schema
from core.recovery_worker import run_reconciliation

def create_broken_fixture(db_path: Path):
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        
        # Гарантируем наличие всех таблиц контура
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS provenance_records (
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

            CREATE TABLE IF NOT EXISTS closing_acts (
                act_number TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                amount_kzt REAL NOT NULL,
                act_hash TEXT NOT NULL,
                file_path TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(order_id) REFERENCES orders(order_id)
            );
        """)

        # Заказ 1: PAID, но записи в closing_acts нет вообще (катастрофический сбой)
        conn.execute("""
            INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage, evidence_ref)
            VALUES ('ORD-ORPHAN-01', 'CLI-01', 'SVC-01', 75000.0, 'PROVENANCE_VERIFIED', 'REF-ORPHAN-01')
        """)
        conn.execute("UPDATE orders SET stage = 'PAID' WHERE order_id = 'ORD-ORPHAN-01'")
        
        conn.execute("""
            INSERT INTO evidence_records (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
            VALUES ('ORD-ORPHAN-01', 'REF-ORPHAN-01', 'ingress_agent', 'bank_statement', 75000.0)
        """)
        ev_id = conn.execute("SELECT id FROM evidence_records WHERE order_id = 'ORD-ORPHAN-01'").fetchone()["id"]
        
        conn.execute("""
            INSERT INTO provenance_records (order_id, evidence_id, provenance_type, provenance_ref, verifier)
            VALUES ('ORD-ORPHAN-01', ?, 'BANK_TX', 'TX-ORPHAN-01', 'provenance_agent')
        """, (ev_id,))

        # Заказ 2: PAID, запись в closing_acts есть, но файл на диске удален/недоступен
        conn.execute("""
            INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage, evidence_ref)
            VALUES ('ORD-LOSTFILE-02', 'CLI-02', 'SVC-02', 120000.0, 'PROVENANCE_VERIFIED', 'REF-LOST-02')
        """)
        conn.execute("UPDATE orders SET stage = 'PAID' WHERE order_id = 'ORD-LOSTFILE-02'")
        
        conn.execute("""
            INSERT INTO evidence_records (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
            VALUES ('ORD-LOSTFILE-02', 'REF-LOST-02', 'ingress_agent', 'bank_statement', 120000.0)
        """)
        ev_id2 = conn.execute("SELECT id FROM evidence_records WHERE order_id = 'ORD-LOSTFILE-02'").fetchone()["id"]
        
        conn.execute("""
            INSERT INTO provenance_records (order_id, evidence_id, provenance_type, provenance_ref, verifier)
            VALUES ('ORD-LOSTFILE-02', ?, 'BANK_TX', 'TX-LOST-02', 'provenance_agent')
        """, (ev_id2,))
        
        conn.execute("""
            INSERT INTO closing_acts (act_number, order_id, amount_kzt, act_hash, file_path)
            VALUES ('ACT-OLD-LOST', 'ORD-LOSTFILE-02', 120000.0, 'OLDHASH', '/tmp/non_existent_file.pdf')
        """)

def test_recovery_worker_heals_missing_acts_and_files(tmp_path, monkeypatch):
    db_file = tmp_path / "recovery_test.db"
    
    def test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr("core.db.get_conn", test_conn)
    monkeypatch.setattr("core.recovery_worker.get_conn", test_conn)
    monkeypatch.setattr("core.act_generator.get_conn", test_conn)
    
    init_schema()
    create_broken_fixture(db_file)
    
    storage_dir = tmp_path / "recovered_acts"
    report = run_reconciliation(acts_dir=storage_dir)
    
    assert report["healed_count"] == 2
    assert "ORD-ORPHAN-01" in report["healed_orders"]
    assert "ORD-LOSTFILE-02" in report["healed_orders"]
    
    with test_conn() as conn:
        acts = conn.execute("SELECT order_id, act_hash, file_path FROM closing_acts").fetchall()
        assert len(acts) == 2
        for act in acts:
            fpath = Path(act["file_path"])
            assert fpath.exists()
            assert fpath.stat().st_size > 0

    # Проверка идемпотентности
    report2 = run_reconciliation(acts_dir=storage_dir)
    assert report2["healed_count"] == 0
