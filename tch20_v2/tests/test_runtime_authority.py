import hashlib
import sqlite3
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from core.ingress_adapter import process_independent_payment
from core.evidence_gate import StateMachine
from core import act_generator
from core import evidence_gate
from core import treasury_controller
from core.treasury_controller import TreasuryController


@pytest.fixture
def runtime_db(tmp_path):
    """Изолированная TCH-20 SQLite БД для runtime authority tests."""
    db_file = tmp_path / "runtime_authority.db"

    conn = sqlite3.connect(db_file)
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
            proof_hash TEXT,
            verified_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE provenance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL UNIQUE,
            evidence_id INTEGER NOT NULL,
            provenance_type TEXT NOT NULL,
            provenance_ref TEXT NOT NULL,
            provenance_hash TEXT,
            verifier TEXT,
            verified_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id),
            FOREIGN KEY(evidence_id) REFERENCES evidence_records(id)
        );

        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            old_stage TEXT,
            new_stage TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            details TEXT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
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
        VALUES
            (?, ?, ?, ?, ?, ?)
    """, (
        "ORD-RUNTIME-001",
        "CLIENT-RUNTIME",
        "SERVICE-RUNTIME",
        85000.0,
        "PAYMENT_PENDING_VERIFICATION",
        None,
    ))

    conn.commit()
    conn.close()

    def get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    return get_conn, tmp_path


def test_cli_paid_gold_act_paths_are_blocked():
    """
    Реальный CLI:
    paid/gold/act не должны становиться transition authority.
    """
    project_root = Path(__file__).resolve().parents[1]
    manage_py = project_root / "manage.py"

    for command in ("paid", "gold", "act"):
        result = subprocess.run(
            [sys.executable, str(manage_py), command],
            cwd=project_root,
            capture_output=True,
            text=True,
        )

        output = (result.stdout + result.stderr).upper()

        assert result.returncode != 0, (
            f"CLI command '{command}' неожиданно завершился успешно:\n"
            f"{result.stdout}\n{result.stderr}"
        )

        assert (
            "BLOCK" in output
            or "FORBIDDEN" in output
            or "DENIED" in output
            or "ЗАПРЕЩ" in output
            or "БЛОК" in output
        ), (
            f"CLI command '{command}' завершился ошибкой, "
            f"но не сообщил о блокировке:\n{result.stdout}\n{result.stderr}"
        )


def test_real_ingress_stops_at_provenance_verified(
    runtime_db,
):
    """
    Runtime invariant:

    PAYMENT_PENDING_VERIFICATION
        -> Evidence
        -> Provenance
        -> PROVENANCE_VERIFIED

    Ingress не имеет права выполнить PAID.
    """
    get_conn_fn, tmp_path = runtime_db

    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch(
             "core.ingress_adapter.EVIDENCE_DIR",
             tmp_path / "evidence",
         ):

        raw_payload = {
            "order_id": "ORD-RUNTIME-001",
            "amount_kzt": 85000.0,
            "source": "bank_statement",
            "transaction_id": "TX-RUNTIME-001",
            "external_reference": "REF-RUNTIME-001",
        }

        result = process_independent_payment(
            raw_payload,
            verifier_id="runtime_ingress_agent",
        )

        conn = get_conn_fn()

        order = conn.execute(
            """
            SELECT stage
            FROM orders
            WHERE order_id = ?
            """,
            ("ORD-RUNTIME-001",),
        ).fetchone()

        evidence = conn.execute(
            """
            SELECT rrn_or_hash
            FROM evidence_records
            WHERE order_id = ?
            """,
            ("ORD-RUNTIME-001",),
        ).fetchone()

        provenance = conn.execute(
            """
            SELECT provenance_ref
            FROM provenance_records
            WHERE order_id = ?
            """,
            ("ORD-RUNTIME-001",),
        ).fetchone()

        conn.close()

        assert result["stage"] == "PROVENANCE_VERIFIED"
        assert order["stage"] == "PROVENANCE_VERIFIED"
        assert order["stage"] != "PAID"
        assert evidence["rrn_or_hash"] == "TX-RUNTIME-001"
        assert provenance is not None


def test_treasury_is_runtime_authority_for_paid_and_act(
    runtime_db,
    monkeypatch,
):
    """
    Единственный полный runtime-chain:

    PROVENANCE_VERIFIED
        -> TrustedGold
        -> ACT preflight
        -> PAID
        -> ACT
    """
    get_conn_fn, tmp_path = runtime_db

    # Сначала настоящий Ingress.
    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch(
             "core.ingress_adapter.EVIDENCE_DIR",
             tmp_path / "evidence",
         ):

        raw_payload = {
            "order_id": "ORD-RUNTIME-001",
            "amount_kzt": 85000.0,
            "source": "bank_statement",
            "transaction_id": "TX-RUNTIME-002",
            "external_reference": "REF-RUNTIME-002",
        }

        process_independent_payment(
            raw_payload,
            verifier_id="runtime_ingress_agent",
        )

    # Treasury и ACT работают с той же изолированной БД.
    monkeypatch.setattr(
        treasury_controller,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        evidence_gate,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        act_generator,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        treasury_controller,
        "establish_trusted_gold",
        lambda order_id, verification_key, verifier: {
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "signature_verified": True,
            "transaction_id": "TX-RUNTIME-002",
            "trusted_payload_hash": "TRUSTED-RUNTIME-002",
        },
    )

    # ACT должен писать только во временный каталог.
    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    fake_module.write_text(
        "# isolated runtime test module\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        act_generator,
        "__file__",
        str(fake_module),
    )

    controller = TreasuryController()

    result = controller.settle_order(
        order_id="ORD-RUNTIME-001",
        trusted_evidence_path=tmp_path / "trusted.json",
        verification_key="RUNTIME-TEST-KEY",
        treasury_officer="runtime_treasury",
    )

    assert result["status"] == "SETTLED"
    assert result["stage"] == "PAID"
    assert result["gold_status"] == "TRUSTED_GOLD_ESTABLISHED"
    assert result["act"] is not None
    assert result["act"].exists()

    conn = get_conn_fn()

    order = conn.execute(
        """
        SELECT stage
        FROM orders
        WHERE order_id = ?
        """,
        ("ORD-RUNTIME-001",),
    ).fetchone()

    act = conn.execute(
        """
        SELECT order_id, amount_kzt, act_hash, file_path
        FROM closing_acts
        WHERE order_id = ?
        """,
        ("ORD-RUNTIME-001",),
    ).fetchone()

    audit = conn.execute(
        """
        SELECT old_stage, new_stage, actor
        FROM audit_log
        WHERE order_id = ?
        ORDER BY id
        """,
        ("ORD-RUNTIME-001",),
    ).fetchall()

    conn.close()

    assert order["stage"] == "PAID"
    assert act is not None
    assert act["order_id"] == "ORD-RUNTIME-001"
    assert float(act["amount_kzt"]) == 85000.0

    act_path = Path(act["file_path"])
    assert act_path.exists()

    content_hash = hashlib.sha256(
        act_path.read_bytes()
    ).hexdigest().upper()

    assert act["act_hash"] == content_hash

    assert any(
        row["old_stage"] == "PROVENANCE_VERIFIED"
        and row["new_stage"] == "PAID"
        and row["actor"] == "runtime_treasury"
        for row in audit
    )


def test_wrong_trusted_transaction_is_blocked_before_paid(
    runtime_db,
    monkeypatch,
):
    """
    Критический runtime invariant:

    Evidence TX != TrustedGold TX

    => TreasuryViolation
    => PAID не возникает
    => ACT не возникает.
    """
    get_conn_fn, tmp_path = runtime_db

    with patch("core.db.get_conn", side_effect=get_conn_fn), \
         patch("core.evidence_gate.get_conn", side_effect=get_conn_fn), \
         patch(
             "core.ingress_adapter.EVIDENCE_DIR",
             tmp_path / "evidence",
         ):

        raw_payload = {
            "order_id": "ORD-RUNTIME-001",
            "amount_kzt": 85000.0,
            "source": "bank_statement",
            "transaction_id": "TX-RUNTIME-CORRECT",
            "external_reference": "REF-RUNTIME-CORRECT",
        }

        process_independent_payment(
            raw_payload,
            verifier_id="runtime_ingress_agent",
        )

    monkeypatch.setattr(
        treasury_controller,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        evidence_gate,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        act_generator,
        "get_conn",
        get_conn_fn,
    )

    monkeypatch.setattr(
        treasury_controller,
        "establish_trusted_gold",
        lambda order_id, verification_key, verifier: {
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "signature_verified": True,
            "transaction_id": "TX-RUNTIME-WRONG",
            "trusted_payload_hash": "TRUSTED-WRONG",
        },
    )

    controller = TreasuryController()

    with pytest.raises(
        treasury_controller.TreasuryViolation,
        match="ACT preflight отказал до PAID",
    ):
        controller.settle_order(
            order_id="ORD-RUNTIME-001",
            trusted_evidence_path=tmp_path / "trusted.json",
            verification_key="RUNTIME-TEST-KEY",
            treasury_officer="runtime_treasury",
        )

    conn = get_conn_fn()

    order = conn.execute(
        """
        SELECT stage
        FROM orders
        WHERE order_id = ?
        """,
        ("ORD-RUNTIME-001",),
    ).fetchone()

    paid_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM orders
        WHERE order_id = ?
          AND stage = 'PAID'
        """,
        ("ORD-RUNTIME-001",),
    ).fetchone()[0]

    act_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM closing_acts
        WHERE order_id = ?
        """,
        ("ORD-RUNTIME-001",),
    ).fetchone()[0]

    conn.close()

    assert order["stage"] == "PROVENANCE_VERIFIED"
    assert paid_count == 0
    assert act_count == 0
