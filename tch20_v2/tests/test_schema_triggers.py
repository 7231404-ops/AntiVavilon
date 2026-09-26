import pytest
import sqlite3
from core.db import init_schema

def test_sqlite_trigger_blocks_direct_insert_paid(tmp_path, monkeypatch):
    """Проверяет запрет вставки заказа сразу в статусе PAID на уровне СУБД."""
    db_file = tmp_path / "trigger_test.db"

    def test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr("core.db.get_conn", test_conn)
    init_schema()

    with pytest.raises(sqlite3.IntegrityError, match="direct insert into PAID stage is strictly forbidden"):
        with test_conn() as conn:
            conn.execute("""
                INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage)
                VALUES ('ORD-ILLEGAL-01', 'CLI-01', 'SVC-01', 50000.0, 'PAID')
            """)

def test_sqlite_trigger_blocks_illegal_stage_jump_to_paid(tmp_path, monkeypatch):
    """Проверяет запрет перевода в PAID из любого статуса, кроме PROVENANCE_VERIFIED."""
    db_file = tmp_path / "trigger_test.db"

    def test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr("core.db.get_conn", test_conn)
    init_schema()

    with test_conn() as conn:
        conn.execute("""
            INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage)
            VALUES ('ORD-JUMP-01', 'CLI-01', 'SVC-01', 50000.0, 'INVOICE_ISSUED')
        """)

    with pytest.raises(sqlite3.IntegrityError, match="order cannot transition to PAID without PROVENANCE_VERIFIED"):
        with test_conn() as conn:
            conn.execute("""
                UPDATE orders SET stage = 'PAID' WHERE order_id = 'ORD-JUMP-01'
            """)

def test_sqlite_trigger_allows_valid_transition(tmp_path, monkeypatch):
    """Проверяет, что легальный переход PROVENANCE_VERIFIED -> PAID разрешен."""
    db_file = tmp_path / "trigger_test.db"

    def test_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr("core.db.get_conn", test_conn)
    init_schema()

    with test_conn() as conn:
        conn.execute("""
            INSERT INTO orders (order_id, client_id, service_code, amount_kzt, stage)
            VALUES ('ORD-VALID-01', 'CLI-01', 'SVC-01', 50000.0, 'PROVENANCE_VERIFIED')
        """)
        conn.execute("""
            UPDATE orders SET stage = 'PAID' WHERE order_id = 'ORD-VALID-01'
        """)
        row = conn.execute("SELECT stage FROM orders WHERE order_id = 'ORD-VALID-01'").fetchone()
        assert row["stage"] == "PAID"
