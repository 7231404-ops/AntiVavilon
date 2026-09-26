import hashlib
import sqlite3

import pytest

from core import act_generator
from core.act_generator import ActGenerationBlocked, generate_signed_act


@pytest.fixture
def act_db(tmp_path):
    db_file = tmp_path / "act_contract.db"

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
        "ORD-ACT-001",
        "CLIENT-ACT",
        "SERVICE-ACT",
        150000.0,
        "PAID",
        "EVIDENCE-ACT-001",
    ))

    cur = conn.execute("""
        INSERT INTO evidence_records
        (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-ACT-001",
        "TX-ACT-001",
        "evidence_agent",
        "bank_statement",
        150000.0,
    ))

    evidence_id = cur.lastrowid

    conn.execute("""
        INSERT INTO provenance_records
        (order_id, evidence_id, provenance_type, provenance_ref, verifier)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-ACT-001",
        evidence_id,
        "BANK",
        "REF-ACT-001",
        "provenance_agent",
    ))

    conn.execute("""
        INSERT INTO audit_log
        (order_id, old_stage, new_stage, actor, reason)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "ORD-ACT-001",
        "PROVENANCE_VERIFIED",
        "PAID",
        "chief_accountant",
        "TrustedGold settlement",
    ))

    conn.commit()
    conn.close()

    def get_conn():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    return get_conn, tmp_path


@pytest.fixture
def valid_trusted_gold():
    return {
        "gold_status": "TRUSTED_GOLD_ESTABLISHED",
        "signature_verified": True,
        "transaction_id": "TX-ACT-001",
        "trusted_payload_hash": "TRUSTED-HASH-001",
    }


def test_act_generation_success_and_closing_act(
    act_db,
    valid_trusted_gold,
    monkeypatch,
):
    get_conn_fn, tmp_path = act_db

    monkeypatch.setattr(act_generator, "get_conn", get_conn_fn)

    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    fake_module.write_text("# test module\n", encoding="utf-8")

    monkeypatch.setattr(
        act_generator,
        "__file__",
        str(fake_module),
    )

    path = generate_signed_act(
        "ORD-ACT-001",
        valid_trusted_gold,
    )

    assert path.exists()
    assert path.read_text(encoding="utf-8")

    sidecar = path.with_suffix(".sha256")
    assert sidecar.exists()

    actual_hash = hashlib.sha256(path.read_bytes()).hexdigest().upper()

    assert actual_hash in sidecar.read_text(encoding="utf-8")

    conn = get_conn_fn()

    order = conn.execute("""
        SELECT stage
        FROM orders
        WHERE order_id = ?
    """, ("ORD-ACT-001",)).fetchone()

    act = conn.execute("""
        SELECT act_number, order_id, amount_kzt, act_hash, file_path
        FROM closing_acts
        WHERE order_id = ?
    """, ("ORD-ACT-001",)).fetchone()

    audit_count = conn.execute("""
        SELECT COUNT(*)
        FROM audit_log
        WHERE order_id = ?
    """, ("ORD-ACT-001",)).fetchone()[0]

    conn.close()

    assert order["stage"] == "PAID"

    assert act is not None
    assert act["order_id"] == "ORD-ACT-001"
    assert float(act["amount_kzt"]) == 150000.0
    assert act["act_hash"] == actual_hash
    assert act["file_path"] == str(path)

    # ACT Generator не должен создавать новый audit transition.
    assert audit_count == 1


def test_act_blocks_without_trusted_gold(act_db):
    get_conn_fn, tmp_path = act_db

    import core.act_generator as module

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(module, "get_conn", get_conn_fn)

    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(module, "__file__", str(fake_module))

    with pytest.raises(
        ActGenerationBlocked,
        match="TrustedGold result",
    ):
        generate_signed_act(
            "ORD-ACT-001",
            None,
        )

    monkeypatch.undo()


def test_act_blocks_when_signature_not_verified(
    act_db,
):
    get_conn_fn, tmp_path = act_db

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(act_generator, "get_conn", get_conn_fn)

    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(act_generator, "__file__", str(fake_module))

    with pytest.raises(
        ActGenerationBlocked,
        match="signature",
    ):
        generate_signed_act(
            "ORD-ACT-001",
            {
                "gold_status": "TRUSTED_GOLD_ESTABLISHED",
                "signature_verified": False,
                "transaction_id": "TX-ACT-001",
            },
        )

    monkeypatch.undo()


def test_act_blocks_on_transaction_mismatch(
    act_db,
    valid_trusted_gold,
):
    get_conn_fn, tmp_path = act_db

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(act_generator, "get_conn", get_conn_fn)

    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(act_generator, "__file__", str(fake_module))

    bad_gold = dict(valid_trusted_gold)
    bad_gold["transaction_id"] = "TX-WRONG"

    with pytest.raises(
        ActGenerationBlocked,
        match="не совпадает",
    ):
        generate_signed_act(
            "ORD-ACT-001",
            bad_gold,
        )

    monkeypatch.undo()


def test_act_blocks_without_paid_closure(
    act_db,
    valid_trusted_gold,
):
    get_conn_fn, tmp_path = act_db

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(act_generator, "get_conn", get_conn_fn)

    fake_module = tmp_path / "core" / "act_generator.py"
    fake_module.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(act_generator, "__file__", str(fake_module))

    conn = get_conn_fn()
    conn.execute("""
        DELETE FROM audit_log
        WHERE order_id = ?
    """, ("ORD-ACT-001",))
    conn.commit()
    conn.close()

    with pytest.raises(
        ActGenerationBlocked,
        match="переход PROVENANCE_VERIFIED",
    ):
        generate_signed_act(
            "ORD-ACT-001",
            valid_trusted_gold,
        )

    monkeypatch.undo()
