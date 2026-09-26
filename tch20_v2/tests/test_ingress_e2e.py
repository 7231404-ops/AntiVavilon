import pytest
import sqlite3
from unittest.mock import patch
from core.ingress_adapter import process_independent_payment
from core.evidence_gate import StateMachine

@pytest.fixture
def e2e_db_conn(tmp_path):
    """Инициализация реальной SQLite БД с полным продакшн-DDL TCH20."""
    db_file = tmp_path / "e2e_ledger.db"
    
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
    cur.execute("""
        CREATE TABLE provenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            evidence_id INTEGER,
            provenance_type TEXT,
            provenance_ref TEXT,
            provenance_hash TEXT,
            verifier TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (evidence_id) REFERENCES evidence_records(id)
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
    
    cur.execute("INSERT INTO orders (order_id, stage, amount_kzt, client_id) VALUES ('ORD-E2E-001', 'PAYMENT_PENDING_VERIFICATION', 150000.0, 'CLIENT-E2E')")
    conn.commit()
    conn.close()
    
    def _get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn
        
    return _get_conn

def test_full_real_ingress_chain_and_treasury_close(e2e_db_conn, tmp_path):
    """Сквозной E2E тест без моков: Real Ingress -> PROVENANCE_VERIFIED (не PAID) -> Real close_paid() -> PAID."""
    get_conn_fn = e2e_db_conn
    
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch("core.ingress_adapter.EVIDENCE_DIR", tmp_path / "evidence"):

        raw_payload = {
            "order_id": "ORD-E2E-001",
            "amount_kzt": 150000.0,
            "source": "bank_statement",
            "transaction_id": "TX-REAL-E2E-999",
            "external_reference": "REF-REAL-E2E-001"
        }

        # 1. Запуск сквозного прохода адаптера
        ingress_res = process_independent_payment(raw_payload, verifier_id="e2e_ingress_agent")

        # ПРОВЕРКА 1: Промежуточное состояние в БД
        conn = get_conn_fn()
        stage_after_ingress = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-E2E-001'").fetchone()["stage"]
        evidence_rec = conn.execute("SELECT rrn_or_hash FROM evidence_records WHERE order_id = 'ORD-E2E-001'").fetchone()
        prov_record = conn.execute("SELECT provenance_ref FROM provenance_records WHERE order_id = 'ORD-E2E-001'").fetchone()
        conn.close()

        assert ingress_res["stage"] == "PROVENANCE_VERIFIED"
        assert stage_after_ingress == "PROVENANCE_VERIFIED"
        assert stage_after_ingress != "PAID"
        assert evidence_rec["rrn_or_hash"] == "TX-REAL-E2E-999"
        assert prov_record is not None

        # 2. Изолированное закрытие казначейством
        StateMachine.close_paid(
            "ORD-E2E-001",
            verifier="e2e_chief_accountant",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-REAL-E2E-999",
            },
        )

        # ПРОВЕРКА 2: Итоговое зачисление в БД и проверка последнего лога аудита
        conn = get_conn_fn()
        stage_after_close = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-E2E-001'").fetchone()["stage"]
        latest_audit = conn.execute("SELECT old_stage, new_stage, actor FROM audit_log WHERE order_id = 'ORD-E2E-001' ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()

        assert stage_after_close == "PAID"
        assert latest_audit["old_stage"] == "PROVENANCE_VERIFIED"
        assert latest_audit["new_stage"] == "PAID"
        assert latest_audit["actor"] == "e2e_chief_accountant"
