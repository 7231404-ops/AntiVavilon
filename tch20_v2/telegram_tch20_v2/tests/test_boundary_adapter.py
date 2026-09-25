import shutil
import tempfile
from pathlib import Path

import pytest

from core import payment_claim
import core.db
from telegram_tch20_v2.boundary_adapter import (
    TelegramBoundaryAdapter,
    TelegramBoundaryError,
)
from telegram_tch20_v2.policy import TelegramAction


REAL_DB = Path("data/tch20_ledger.db")

def get_conn():
    return core.db.get_conn()


@pytest.fixture
def test_db(monkeypatch):
    import sys
    tmpdir = Path(tempfile.mkdtemp(prefix="tch20_telegram_regression_"))
    db_path = tmpdir / "tch20_ledger.db"

    shutil.copy2(REAL_DB, db_path)

    import core.db
    import core.evidence_gate

    def test_conn():
        conn = core.db.sqlite3.connect(db_path)
        conn.row_factory = core.db.sqlite3.Row
        return conn

    monkeypatch.setattr(core.db, "get_conn", test_conn)
    monkeypatch.setattr(core.db, "DB_FILE", db_path)
    monkeypatch.setattr(core.evidence_gate, "get_conn", test_conn)

    monkeypatch.setattr(
        payment_claim,
        "StateMachine",
        core.evidence_gate.StateMachine,
    )

    with test_conn() as conn:
        conn.execute(
            """
            INSERT INTO orders
            (
                order_id,
                client_id,
                service_code,
                amount_kzt,
                stage
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "TEST-TELEGRAM-REGRESSION",
                "TEST-CLIENT",
                "TEST-SERVICE",
                85000,
                "INVOICE_ISSUED",
            ),
        )
        conn.commit()

    yield db_path

    shutil.rmtree(tmpdir, ignore_errors=True)


def test_payment_claim_reaches_pending_not_paid(test_db):
    adapter = TelegramBoundaryAdapter()

    result = adapter.submit_claim(
        TelegramAction.PAYMENT_CLAIM,
        "TEST-TELEGRAM-REGRESSION",
        "Оплата заявлена клиентом.",
    )

    assert result["accepted"] is True
    assert result["stage"] == "PAYMENT_PENDING_VERIFICATION"

    with core.db.get_conn() as conn:
        row = conn.execute(
            """
            SELECT stage
            FROM orders
            WHERE order_id=?
            """,
            ("TEST-TELEGRAM-REGRESSION",),
        ).fetchone()

    assert row["stage"] == "PAYMENT_PENDING_VERIFICATION"
    assert row["stage"] != "PAID"


def test_receipt_submitted_reaches_pending(test_db):
    adapter = TelegramBoundaryAdapter()

    result = adapter.submit_claim(
        TelegramAction.RECEIPT_SUBMITTED,
        "TEST-TELEGRAM-REGRESSION",
        "Чек отправлен.",
    )

    assert result["stage"] == "PAYMENT_PENDING_VERIFICATION"

    with core.db.get_conn() as conn:
        row = conn.execute(
            """
            SELECT stage
            FROM orders
            WHERE order_id=?
            """,
            ("TEST-TELEGRAM-REGRESSION",),
        ).fetchone()

    assert row["stage"] != "PAID"


@pytest.mark.parametrize(
    "action",
    [
        TelegramAction.PAID_REQUEST,
        TelegramAction.ACT_REQUEST,
        TelegramAction.GOLD_REQUEST,
    ],
)
def test_treasury_actions_blocked_without_db_change(
    test_db,
    action,
):
    adapter = TelegramBoundaryAdapter()

    with core.db.get_conn() as conn:
        before = conn.execute(
            """
            SELECT stage
            FROM orders
            WHERE order_id=?
            """,
            ("TEST-TELEGRAM-REGRESSION",),
        ).fetchone()["stage"]

    with pytest.raises(TelegramBoundaryError):
        adapter.submit_claim(
            action,
            "TEST-TELEGRAM-REGRESSION",
            "forbidden request",
        )

    with core.db.get_conn() as conn:
        after = conn.execute(
            """
            SELECT stage
            FROM orders
            WHERE order_id=?
            """,
            ("TEST-TELEGRAM-REGRESSION",),
        ).fetchone()["stage"]

    assert before == after
    assert after != "PAID"


def test_empty_order_blocked(test_db):
    adapter = TelegramBoundaryAdapter()

    with pytest.raises(TelegramBoundaryError):
        adapter.submit_claim(
            TelegramAction.PAYMENT_CLAIM,
            "",
            "payment claim",
        )


def test_empty_message_blocked(test_db):
    adapter = TelegramBoundaryAdapter()

    with pytest.raises(TelegramBoundaryError):
        adapter.submit_claim(
            TelegramAction.PAYMENT_CLAIM,
            "TEST-TELEGRAM-REGRESSION",
            "",
        )


def test_audit_records_client_claim(test_db):
    adapter = TelegramBoundaryAdapter()

    adapter.submit_claim(
        TelegramAction.PAYMENT_CLAIM,
        "TEST-TELEGRAM-REGRESSION",
        "claim audit test",
    )

    with core.db.get_conn() as conn:
        row = conn.execute(
            """
            SELECT old_stage, new_stage, actor
            FROM audit_log
            WHERE order_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            ("TEST-TELEGRAM-REGRESSION",),
        ).fetchone()

    assert row["old_stage"] == "INVOICE_ISSUED"
    assert row["new_stage"] == "PAYMENT_PENDING_VERIFICATION"
    assert row["actor"] == "client"
