import pytest
import sqlite3
from unittest.mock import patch
from core.ingress_adapter import process_independent_payment
from core.independent_source import APPROVED_SOURCES

@pytest.fixture
def mock_db_conn(tmp_path):
    """Инициализация SQLite БД с существующим заказом для Ingress."""
    db_file = tmp_path / "test_ledger.db"
    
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
    cur.execute("INSERT INTO orders VALUES ('ORD-INGRESS-001', 'PAYMENT_PENDING_VERIFICATION', 85000.0, 'CLIENT-101')")
    conn.commit()
    conn.close()
    
    def _get_test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn
        
    return _get_test_conn, db_file

def test_independent_ingress_stops_at_provenance_verified(mock_db_conn):
    """Инвариант Ingress: Независимый обработчик завершается на PROVENANCE_VERIFIED и не имеет доступа к close_paid."""
    get_conn_fn, _ = mock_db_conn
    
    mock_evidence = {
        "status": "LOCAL_EVIDENCE_VERIFIED",
        "evidence_id": "EV-TEST-1001",
        "order_id": "ORD-INGRESS-001",
        "proof_hash": "PROOF_HASH_123"
    }
    mock_provenance = {
        "stage": "PROVENANCE_VERIFIED",
        "provenance_hash": "HASH_PROVENANCE_XYZ",
        "provenance_ref": "REF-PROV-999",
        "order_id": "ORD-INGRESS-001"
    }

    valid_source = sorted(list(APPROVED_SOURCES))[0]  # bank_api

    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.StateMachine.verify_and_close", return_value=mock_evidence) as mock_vac, \
         patch("core.evidence_gate.StateMachine.verify_provenance", return_value=mock_provenance) as mock_vp, \
         patch("core.evidence_gate.StateMachine.close_paid") as mock_cp:

        raw_payload = {
            "order_id": "ORD-INGRESS-001",
            "amount_kzt": 85000.0,
            "source": valid_source,
            "transaction_id": "TX-1C-9988",
            "external_reference": "REF-EXT-STATEMENT-2026-001"
        }

        result = process_independent_payment(raw_payload, verifier_id="ingress_verifier_bot")

        # 1. Проверяем прохождение шлюзов Evidence и Provenance
        mock_vac.assert_called_once()
        mock_vp.assert_called_once()

        # 2. Главный инвариант: close_paid физически НЕ вызвался
        mock_cp.assert_not_called()

        # 3. Результат выполнения - PROVENANCE_VERIFIED
        assert result["stage"] == "PROVENANCE_VERIFIED"
        assert result["order_id"] == "ORD-INGRESS-001"
