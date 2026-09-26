import pytest
import sqlite3
from unittest.mock import patch
from core.evidence_gate import StateMachine

@pytest.fixture
def mock_db_conn(tmp_path):
    """Инициализация SQLite БД с полным DDL продакшн-схемы TCH20."""
    db_file = tmp_path / "test_ledger.db"
    
    conn = sqlite3.connect(db_file)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            stage TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            client_id TEXT NOT NULL,
            evidence_ref TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE provenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            provenance_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            old_stage TEXT,
            new_stage TEXT,
            actor TEXT,
            reason TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 1. PENDING без доказательств
    cur.execute("INSERT INTO orders (order_id, stage, amount_kzt, client_id) VALUES ('ORD-INV-001', 'PAYMENT_PENDING_VERIFICATION', 100000.0, 'CLIENT-1')")
    
    # 2. PROVENANCE_VERIFIED с записью в provenance_records
    cur.execute("INSERT INTO orders (order_id, stage, amount_kzt, client_id, evidence_ref) VALUES ('ORD-INV-002', 'PROVENANCE_VERIFIED', 200000.0, 'CLIENT-2', 'EV-999')")
    cur.execute("INSERT INTO provenance_records (order_id, provenance_hash) VALUES ('ORD-INV-002', 'HASH_PROOF_ABC123')")
    
    # 3. Уже PAID
    cur.execute("INSERT INTO orders (order_id, stage, amount_kzt, client_id, evidence_ref) VALUES ('ORD-INV-003', 'PAID', 300000.0, 'CLIENT-3', 'EV-888')")
    cur.execute("INSERT INTO provenance_records (order_id, provenance_hash) VALUES ('ORD-INV-003', 'HASH_PROOF_XYZ789')")
    
    conn.commit()
    conn.close()
    
    def _get_test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn
        
    return _get_test_conn, db_file

def test_invariant_no_provenance_no_paid(mock_db_conn):
    """Инвариант 1: Прямой переход PENDING -> PAID запрещен."""
    get_conn_fn, _ = mock_db_conn
    
    with patch("core.evidence_gate.get_conn", side_effect=get_conn_fn):
        with pytest.raises(Exception):
            StateMachine.close_paid(
                order_id="ORD-INV-001",
                verifier="unauthorized_actor",
                trusted_gold_result={
                    "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                    "transaction_id": "TX-INV-001",
                },
            )
    
    conn = get_conn_fn()
    stage = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-INV-001'").fetchone()["stage"]
    conn.close()
    
    assert stage == "PAYMENT_PENDING_VERIFICATION"

def test_invariant_provenance_to_paid_success(mock_db_conn):
    """Инвариант 2: Переход PROVENANCE_VERIFIED -> PAID разрешен при наличии записи provenance и пишет аудит."""
    get_conn_fn, _ = mock_db_conn
    
    with patch("core.evidence_gate.get_conn", side_effect=get_conn_fn):
        StateMachine.close_paid(
            order_id="ORD-INV-002",
            verifier="chief_accountant",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-INV-002",
            },
        )
    
    conn = get_conn_fn()
    stage = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-INV-002'").fetchone()["stage"]
    audit = conn.execute("SELECT old_stage, new_stage, actor, reason FROM audit_log WHERE order_id = 'ORD-INV-002'").fetchone()
    conn.close()
    
    assert stage == "PAID"
    assert audit["old_stage"] == "PROVENANCE_VERIFIED"
    assert audit["new_stage"] == "PAID"
    assert audit["actor"] == "chief_accountant"
    assert "PROVENANCE_VERIFIED" in audit["reason"]

def test_invariant_replay_paid_blocked(mock_db_conn):
    """Инвариант 3: Повторный вызов close_paid на уже оплаченном заказе блокируется."""
    get_conn_fn, _ = mock_db_conn
    
    with patch("core.evidence_gate.get_conn", side_effect=get_conn_fn):
        with pytest.raises(Exception):
            StateMachine.close_paid(
                order_id="ORD-INV-003",
                verifier="replay_actor",
                trusted_gold_result={
                    "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                    "transaction_id": "TX-INV-003",
                },
            )
    
    conn = get_conn_fn()
    stage = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-INV-003'").fetchone()["stage"]
    conn.close()
    
    assert stage == "PAID"
