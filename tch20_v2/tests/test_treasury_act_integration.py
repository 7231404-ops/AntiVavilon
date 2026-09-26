import hashlib
import sqlite3

import pytest

from core import act_generator
from core import evidence_gate
from core import treasury_controller
from core.treasury_controller import TreasuryController


@pytest.fixture
def treasury_act_db(tmp_path):
    db_file = tmp_path / "treasury_act.db"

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

        CREATE TABLE audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            old_stage TEXT,
            new_stage TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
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
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        "ORD-TREASURY-ACT-001",
        "CLIENT-TREASURY",
        "SERVICE-TREASURY",
        200000.0,
        "PROVENANCE_VERIFIED",
        "EVIDENCE-TREASURY-001",
    ))

    evidence_id = conn.execute("""
        INSERT INTO evidence_records
        (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
        VALUES (?, ?, ?, ?, ?)
        RETURNING id
    """, (
        "ORD-TREASURY-ACT-001",
        "TX-TREASURY-001",
        "ingress_agent",
        "bank_statement",
        200000.0,
    )).fetchone()["id"]

    conn.execute("""
        INSERT INTO provenance_records
        (order_id, evidence_id, provenance_type, provenance_ref, verifier)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-TREASURY-ACT-001",
        evidence_id,
        "BANK",
        "REF-TREASURY-001",
        "provenance_agent",
    ))

    conn.execute("""
        INSERT INTO audit_log
        (order_id, old_stage, new_stage, actor, reason)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-TREASURY-ACT-001",
        "LOCAL_EVIDENCE_VERIFIED",
        "PROVENANCE_VERIFIED",
        "provenance_agent",
        "Provenance verified",
    ))

    conn.commit()
    conn.close()

    def get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    return get_conn, tmp_path


def test_real_treasury_to_act_chain(
    treasury_act_db,
    monkeypatch,
):
    get_conn_fn, tmp_path = treasury_act_db

    # КРИТИЧНО:
    # TreasuryController, EvidenceGate и ACT Generator
    # работают только с изолированной test DB.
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

    # TrustedGold boundary изолирован.
    # Реальные close_paid() и generate_signed_act()
    # НЕ подменяются.
    monkeypatch.setattr(
        treasury_controller,
        "establish_trusted_gold",
        lambda order_id, verification_key, verifier: {
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "signature_verified": True,
            "transaction_id": "TX-TREASURY-001",
            "trusted_payload_hash": "TRUSTED-TREASURY-001",
        },
    )

    # ACT Generator пишет только в pytest tmp_path.
    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    fake_module.write_text(
        "# isolated test module\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        act_generator,
        "__file__",
        str(fake_module),
    )

    controller = TreasuryController()

    result = controller.settle_order(
        order_id="ORD-TREASURY-ACT-001",
        trusted_evidence_path=tmp_path / "trusted.json",
        verification_key="TEST-KEY",
        treasury_officer="chief_accountant",
    )

    assert result["status"] == "SETTLED"
    assert result["order_id"] == "ORD-TREASURY-ACT-001"
    assert result["stage"] == "PAID"
    assert result["gold_status"] == "TRUSTED_GOLD_ESTABLISHED"

    act_path = result["act"]

    assert act_path is not None
    assert act_path.exists()

    content_hash = hashlib.sha256(
        act_path.read_bytes()
    ).hexdigest().upper()

    sidecar = act_path.with_suffix(".sha256")

    assert sidecar.exists()
    assert content_hash in sidecar.read_text(
        encoding="utf-8"
    )

    conn = get_conn_fn()

    order = conn.execute("""
        SELECT stage
        FROM orders
        WHERE order_id = ?
    """, ("ORD-TREASURY-ACT-001",)).fetchone()

    act = conn.execute("""
        SELECT act_number, order_id, amount_kzt, act_hash, file_path
        FROM closing_acts
        WHERE order_id = ?
    """, ("ORD-TREASURY-ACT-001",)).fetchone()

    audit_rows = conn.execute("""
        SELECT old_stage, new_stage, actor
        FROM audit_log
        WHERE order_id = ?
        ORDER BY id
    """, ("ORD-TREASURY-ACT-001",)).fetchall()

    conn.close()

    assert order["stage"] == "PAID"

    assert act is not None
    assert act["order_id"] == "ORD-TREASURY-ACT-001"
    assert float(act["amount_kzt"]) == 200000.0
    assert act["act_hash"] == content_hash
    assert act["file_path"] == str(act_path)

    assert any(
        row["old_stage"] == "PROVENANCE_VERIFIED"
        and row["new_stage"] == "PAID"
        and row["actor"] == "chief_accountant"
        for row in audit_rows
    )

    # В fixture был один переход:
    # LOCAL_EVIDENCE_VERIFIED -> PROVENANCE_VERIFIED
    # Treasury добавляет ровно один:
    # PROVENANCE_VERIFIED -> PAID
    #
    # ACT Generator собственного transition не создаёт.
    assert len(audit_rows) == 2


def test_treasury_chain_blocks_wrong_transaction_before_paid(
    treasury_act_db,
    monkeypatch,
):
    get_conn_fn, tmp_path = treasury_act_db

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
            "transaction_id": "TX-WRONG",
            "trusted_payload_hash": "TRUSTED-WRONG",
        },
    )

    controller = TreasuryController()

    with pytest.raises(
        treasury_controller.TreasuryViolation,
        match="ACT preflight отказал до PAID",
    ):
        controller.settle_order(
            order_id="ORD-TREASURY-ACT-001",
            trusted_evidence_path=tmp_path / "trusted.json",
            verification_key="TEST-KEY",
            treasury_officer="chief_accountant",
        )

    conn = get_conn_fn()

    stage = conn.execute(
        """
        SELECT stage
        FROM orders
        WHERE order_id = ?
        """,
        ("ORD-TREASURY-ACT-001",),
    ).fetchone()["stage"]

    paid_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM audit_log
        WHERE order_id = ?
          AND old_stage = 'PROVENANCE_VERIFIED'
          AND new_stage = 'PAID'
        """,
        ("ORD-TREASURY-ACT-001",),
    ).fetchone()[0]

    act_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM closing_acts
        WHERE order_id = ?
        """,
        ("ORD-TREASURY-ACT-001",),
    ).fetchone()[0]

    conn.close()

    # Ключевой инвариант:
    # известный ACT-конфликт блокируется ДО PAID.
    assert stage == "PROVENANCE_VERIFIED"
    assert paid_count == 0
    assert act_count == 0
