import pytest
import sqlite3
from unittest.mock import patch
from core.ingress_adapter import process_independent_payment, IngressBlocked

@pytest.fixture
def negative_db_conn(tmp_path):
    """Инициализация БД для проверки негативных сценариев."""
    db_file = tmp_path / "negative_ledger.db"
    conn = sqlite3.connect(db_file)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            stage TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            client_id TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE evidence_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            rrn_or_hash TEXT UNIQUE NOT NULL,
            verifier TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            proof_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 1. Штатный заказ в PENDING (100,000 KZT)
    cur.execute("INSERT INTO orders VALUES ('ORD-NEG-001', 'PAYMENT_PENDING_VERIFICATION', 100000.0, 'CLIENT-1')")
    
    # 2. Заказ уже в статусе PAID (нельзя обрабатывать повторно)
    cur.execute("INSERT INTO orders VALUES ('ORD-NEG-002', 'PAID', 200000.0, 'CLIENT-2')")
    
    # 3. Заказ под Replay-атаку по transaction_id
    cur.execute("INSERT INTO orders VALUES ('ORD-NEG-003', 'PAYMENT_PENDING_VERIFICATION', 300000.0, 'CLIENT-3')")
    cur.execute("INSERT INTO evidence_records (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt) VALUES ('ORD-NEG-003', 'TX-REPLAY-USED', 'system', 'LOCAL_EVIDENCE', 300000.0)")
    
    conn.commit()
    conn.close()
    
    def _get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn
        
    return _get_conn

def test_negative_unapproved_source(negative_db_conn, tmp_path):
    """Отказ 1: Источник отсутствует в APPROVED_SOURCES (например, 'fake_gateway')."""
    get_conn_fn = negative_db_conn
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):
        
        payload = {
            "order_id": "ORD-NEG-001",
            "amount_kzt": 100000.0,
            "source": "fake_gateway",
            "transaction_id": "TX-1",
            "external_reference": "REF-1"
        }
        with pytest.raises(IngressBlocked, match="не разрешён"):
            process_independent_payment(payload, verifier_id="agent_bot")

def test_negative_amount_mismatch(negative_db_conn, tmp_path):
    """Отказ 2: Сумма платежа (100,001 KZT) не совпадает с суммой заказа в БД (100,000 KZT)."""
    get_conn_fn = negative_db_conn
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):
        
        payload = {
            "order_id": "ORD-NEG-001",
            "amount_kzt": 100001.0,
            "source": "bank_statement",
            "transaction_id": "TX-2",
            "external_reference": "REF-2"
        }
        with pytest.raises(IngressBlocked, match="несовпадение суммы"):
            process_independent_payment(payload, verifier_id="agent_bot")

def test_negative_invalid_initial_stage(negative_db_conn, tmp_path):
    """Отказ 3: Попытка провести независимый платеж для заказа, который уже находится в статусе PAID."""
    get_conn_fn = negative_db_conn
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):
        
        payload = {
            "order_id": "ORD-NEG-002",
            "amount_kzt": 200000.0,
            "source": "bank_statement",
            "transaction_id": "TX-3",
            "external_reference": "REF-3"
        }
        with pytest.raises(IngressBlocked, match="Нельзя подтвердить оплату из состояния PAID"):
            process_independent_payment(payload, verifier_id="agent_bot")

def test_negative_replay_transaction_id(negative_db_conn, tmp_path):
    """Отказ 4: Повторное использование уже зарегистрированного transaction_id ('TX-REPLAY-USED')."""
    get_conn_fn = negative_db_conn
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):
        
        payload = {
            "order_id": "ORD-NEG-003",
            "amount_kzt": 300000.0,
            "source": "bank_statement",
            "transaction_id": "TX-REPLAY-USED",
            "external_reference": "REF-4"
        }
        with pytest.raises(IngressBlocked, match="transaction_id уже использован"):
            process_independent_payment(payload, verifier_id="agent_bot")

def test_negative_bank_confirmation_mismatch(negative_db_conn, tmp_path):
    """Отказ 5: Источник 'bank_confirmation' проходит нормализатор, но блокируется шлюзом Evidence Gate."""
    get_conn_fn = negative_db_conn
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):
        
        payload = {
            "order_id": "ORD-NEG-001",
            "amount_kzt": 100000.0,
            "source": "bank_confirmation",
            "transaction_id": "TX-BC-001",
            "external_reference": "REF-BC-001"
        }
        with pytest.raises(IngressBlocked, match="неизвестный source=bank_confirmation"):
            process_independent_payment(payload, verifier_id="agent_bot")
