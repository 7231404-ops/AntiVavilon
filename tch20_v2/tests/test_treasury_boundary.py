import pytest
import sqlite3
from core.evidence_gate import StateMachine, EvidenceGateViolation

@pytest.fixture
def treasury_db(tmp_path):
    """Создание изолированной тестовой БД с полной DDL-схемой TCH20."""
    db_file = tmp_path / "treasury_ledger.db"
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
            evidence_id INTEGER,
            provenance_type TEXT,
            provenance_ref TEXT,
            provenance_hash TEXT,
            verifier TEXT,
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
    
    # 1. Готовый к казначейскому закрытию заказ (+ запись в provenance_records)
    cur.execute("INSERT INTO orders VALUES ('ORD-PROV-OK', 'PROVENANCE_VERIFIED', 50000.0, 'CLIENT-1', 'EV-REF-1', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO provenance_records (order_id, provenance_hash, verifier) VALUES ('ORD-PROV-OK', 'HASH-123', 'system')")
    
    # 2. Неготовность: стадия PENDING
    cur.execute("INSERT INTO orders VALUES ('ORD-PENDING', 'PAYMENT_PENDING_VERIFICATION', 50000.0, 'CLIENT-2', NULL, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
    
    # 3. Неготовность: стадия LOCAL_EVIDENCE
    cur.execute("INSERT INTO orders VALUES ('ORD-LOCAL', 'LOCAL_EVIDENCE_VERIFIED', 50000.0, 'CLIENT-3', 'EV-REF-3', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
    
    # 4. Уже закрытый заказ (PAID)
    cur.execute("INSERT INTO orders VALUES ('ORD-PAID', 'PAID', 50000.0, 'CLIENT-4', 'EV-REF-4', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")

    conn.commit()
    conn.close()

    def _get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    return _get_conn

# ---------------------------------------------------------
# ПОЗИТИВНЫЕ И НЕГАТИВНЫЕ ИНВАРИАНТЫ CLOSE_PAID
# ---------------------------------------------------------

def test_treasury_close_success(treasury_db, monkeypatch):
    """Штатный переход: PROVENANCE_VERIFIED -> PAID с фиксацией audit_log."""
    get_conn = treasury_db
    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    res = StateMachine.close_paid(
        "ORD-PROV-OK",
        verifier="chief_treasurer",
        trusted_gold_result={
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "transaction_id": "TX-PROV-OK",
        },
    )

    assert res["stage"] == "PAID"
    assert res["order_id"] == "ORD-PROV-OK"

    # Проверка физического изменения в БД
    conn = get_conn()
    order = conn.execute("SELECT stage FROM orders WHERE order_id='ORD-PROV-OK'").fetchone()
    audit = conn.execute("SELECT old_stage, new_stage, actor FROM audit_log WHERE order_id='ORD-PROV-OK' ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()

    assert order["stage"] == "PAID"
    assert audit["old_stage"] == "PROVENANCE_VERIFIED"
    assert audit["new_stage"] == "PAID"
    assert audit["actor"] == "chief_treasurer"

def test_reject_close_from_pending(treasury_db, monkeypatch):
    """Отказ: Запрещен прямой перевод в PAID из PAYMENT_PENDING_VERIFICATION."""
    get_conn = treasury_db
    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    with pytest.raises(EvidenceGateViolation, match="PAID запрещён: текущий stage = PAYMENT_PENDING_VERIFICATION"):
        StateMachine.close_paid(
            "ORD-PENDING",
            verifier="chief_treasurer",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-PENDING",
            },
        )

def test_reject_close_from_local_evidence(treasury_db, monkeypatch):
    """Отказ: Запрещен прямой перевод в PAID из LOCAL_EVIDENCE_VERIFIED (пропуск Provenance Gate)."""
    get_conn = treasury_db
    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    with pytest.raises(EvidenceGateViolation, match="PAID запрещён: текущий stage = LOCAL_EVIDENCE_VERIFIED"):
        StateMachine.close_paid(
            "ORD-LOCAL",
            verifier="chief_treasurer",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-LOCAL",
            },
        )

def test_reject_replay_on_already_paid(treasury_db, monkeypatch):
    """Отказ: Повторный вызов close_paid на заказе в статусе PAID блокируется."""
    get_conn = treasury_db
    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    with pytest.raises(EvidenceGateViolation, match="PAID запрещён: текущий stage = PAID"):
        StateMachine.close_paid(
            "ORD-PAID",
            verifier="chief_treasurer",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-PAID",
            },
        )

def test_reject_nonexistent_order(treasury_db, monkeypatch):
    """Отказ: Заказ отсутствует в реестре."""
    get_conn = treasury_db
    monkeypatch.setattr("core.evidence_gate.get_conn", get_conn)

    with pytest.raises(EvidenceGateViolation, match="Заказ ORD-GHOST не найден"):
        StateMachine.close_paid(
            "ORD-GHOST",
            verifier="chief_treasurer",
            trusted_gold_result={
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "transaction_id": "TX-GHOST",
            },
        )
