#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/AntiVavilon/tch20_v2"
mkdir -p "$BASE"/{data,acts,core}

cat > "$BASE/core/__init__.py" <<'PY'
PY

cat > "$BASE/core/db.py" <<'PY'
import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "data" / "tch20_ledger.db"

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_schema():
    with get_conn() as conn:
        conn.executescript("""
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            client_id TEXT NOT NULL,
            service_code TEXT NOT NULL,
            amount_kzt REAL NOT NULL CHECK(amount_kzt > 0),
            stage TEXT NOT NULL CHECK(stage IN (
                'INVOICE_ISSUED',
                'PAYMENT_PENDING_VERIFICATION',
                'PAID',
                'CANCELLED'
            )),
            evidence_ref TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS evidence_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            rrn_or_hash TEXT NOT NULL UNIQUE,
            verifier TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            amount_kzt REAL NOT NULL,
            verified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            old_stage TEXT,
            new_stage TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        );
        """)

if __name__ == "__main__":
    init_schema()
    print("OK: tch20_ledger.db initialized")
PY

cat > "$BASE/core/evidence_gate.py" <<'PY'
from .db import get_conn

class EvidenceGateViolation(Exception):
    pass

class StateMachine:

    @staticmethod
    def create_order(order_id, client_id, service_code, amount_kzt):
        with get_conn() as conn:
            conn.execute("""
                INSERT INTO orders
                (order_id, client_id, service_code, amount_kzt, stage)
                VALUES (?, ?, ?, ?, 'INVOICE_ISSUED')
            """, (order_id, client_id, service_code, amount_kzt))

            conn.execute("""
                INSERT INTO audit_log
                (order_id, old_stage, new_stage, actor, reason)
                VALUES (?, NULL, 'INVOICE_ISSUED', 'system',
                        'Выставлен счет ТЧ-20')
            """, (order_id,))

    @staticmethod
    def claim_payment(order_id, client_comment):
        with get_conn() as conn:
            row = conn.execute(
                "SELECT stage FROM orders WHERE order_id=?",
                (order_id,)
            ).fetchone()

            if not row:
                raise EvidenceGateViolation("Ордер не найден.")

            if row["stage"] == "PAID":
                raise EvidenceGateViolation("Ордер уже PAID.")

            old = row["stage"]

            conn.execute("""
                UPDATE orders
                SET stage='PAYMENT_PENDING_VERIFICATION',
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
            """, (order_id,))

            conn.execute("""
                INSERT INTO audit_log
                (order_id, old_stage, new_stage, actor, reason)
                VALUES (?, ?, 'PAYMENT_PENDING_VERIFICATION',
                        'client', ?)
            """, (order_id, old, client_comment))

    @staticmethod
    def verify_and_close(order_id, rrn, verifier):
        rrn = rrn.strip()

        if len(rrn) < 6:
            raise EvidenceGateViolation(
                "Evidence отклонено: RRN/hash слишком короткий."
            )

        with get_conn() as conn:
            row = conn.execute("""
                SELECT amount_kzt, stage
                FROM orders
                WHERE order_id=?
            """, (order_id,)).fetchone()

            if not row:
                raise EvidenceGateViolation("Ордер не найден.")

            if row["stage"] != "PAYMENT_PENDING_VERIFICATION":
                raise EvidenceGateViolation(
                    f"Нельзя подтвердить оплату из состояния {row['stage']}."
                )

            conn.execute("""
                INSERT INTO evidence_records
                (order_id, rrn_or_hash, verifier, evidence_type, amount_kzt)
                VALUES (?, ?, ?, 'BANK_RRN_PROOF', ?)
            """, (order_id, rrn, verifier, row["amount_kzt"]))

            conn.execute("""
                UPDATE orders
                SET stage='PAID',
                    evidence_ref=?,
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
            """, (rrn, order_id))

            conn.execute("""
                INSERT INTO audit_log
                (order_id, old_stage, new_stage, actor, reason)
                VALUES (?, ?, 'PAID', ?, ?)
            """, (
                order_id,
                row["stage"],
                verifier,
                "Evidence Gate: платеж подтвержден"
            ))
PY

cat > "$BASE/core/act_generator.py" <<'PY'
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from .db import get_conn

class ActGenerationBlocked(Exception):
    pass

def generate_signed_act(order_id):
    with get_conn() as conn:
        row = conn.execute("""
            SELECT
                o.order_id,
                o.client_id,
                o.service_code,
                o.amount_kzt,
                o.stage,
                o.evidence_ref,
                e.verified_at,
                e.verifier
            FROM orders o
            JOIN evidence_records e
              ON e.order_id=o.order_id
            WHERE o.order_id=?
              AND o.stage='PAID'
        """, (order_id,)).fetchone()

    if not row:
        raise ActGenerationBlocked(
            "ACT BLOCKED: нет подтвержденного Evidence."
        )

    now = datetime.now()
    deadline = now + timedelta(days=1)

    digest = hashlib.sha256(
        f"{row['order_id']}:{row['evidence_ref']}:{row['amount_kzt']}"
        .encode()
    ).hexdigest().upper()

    short_hash = digest[:12]

    path = (
        Path(__file__).resolve().parent.parent /
        "acts" /
        f"ACT_{row['order_id']}_{short_hash}.txt"
    )

    content = f"""================================================================================
АКТ ПРИЕМА-ПЕРЕДАЧИ ОБЯЗАТЕЛЬСТВ И ВНЕДРЕНИЯ ТЧ-20
Суверенный контур «АнтиВавилон» | v2
Номер акта:      ACT-{row['order_id']}-{short_hash}
Дата выпуска:    {now:%d.%m.%Y %H:%M:%S}
================================================================================

ЗАКАЗЧИК:        {row['client_id']}
ОБЪЕКТ:          ТЧ-20 / ТУ-1 / ТУ-152
СЕРВИС:          {row['service_code']}

EVIDENCE GATE
Статус:          PAID
Сумма:           {row['amount_kzt']:.2f} KZT
RRN / HASH:      {row['evidence_ref']}
Валидатор:       {row['verifier']}
Верификация:     {row['verified_at']}

СРОК:
Инспекционный срез: {deadline:%d.%m.%Y} 12:00

SHA256 ACT:
{digest}

================================================================================
"""

    path.write_text(content, encoding="utf-8")
    return path
PY

cat > "$BASE/manage.py" <<'PY'
#!/usr/bin/env python3
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from core.db import init_schema, get_conn
from core.evidence_gate import StateMachine
from core.act_generator import generate_signed_act, ActGenerationBlocked

def usage():
    print("""
TCH-20 v2 CLI

  init
  new <order> <client> <sum>
  claim <order> "<message>"
  verify <order> <rrn> <verifier>
  act <order>
  log <order>
""")

def main():
    if len(sys.argv) < 2:
        usage()
        return

    cmd = sys.argv[1]

    if cmd == "init":
        init_schema()
        print("OK: database initialized")

    elif cmd == "new":
        StateMachine.create_order(
            sys.argv[2],
            sys.argv[3],
            "TCH20-PILOT",
            float(sys.argv[4])
        )
        print("OK: INVOICE_ISSUED")

    elif cmd == "claim":
        StateMachine.claim_payment(sys.argv[2], sys.argv[3])
        print("OK: PAYMENT_PENDING_VERIFICATION")
        print("PAID NOT SET")

    elif cmd == "verify":
        StateMachine.verify_and_close(
            sys.argv[2],
            sys.argv[3],
            sys.argv[4]
        )
        print("OK: PAID")

    elif cmd == "act":
        try:
            path = generate_signed_act(sys.argv[2])
            print(f"OK: ACT CREATED: {path}")
            print(path.read_text(encoding="utf-8"))
        except ActGenerationBlocked as e:
            print(f"BLOCKED: {e}")
            sys.exit(2)

    elif cmd == "log":
        with get_conn() as conn:
            rows = conn.execute("""
                SELECT timestamp, old_stage, new_stage, actor, reason
                FROM audit_log
                WHERE order_id=?
                ORDER BY id
            """, (sys.argv[2],)).fetchall()

            for r in rows:
                print(
                    f"[{r['timestamp']}] "
                    f"{r['old_stage']} -> {r['new_stage']} | "
                    f"{r['actor']} | {r['reason']}"
                )

    else:
        usage()

if __name__ == "__main__":
    main()
PY

chmod +x "$BASE/manage.py"

python3 "$BASE/core/db.py"

echo
echo "=============================================="
echo "TCH20 v2 INSTALLED"
echo "BASE: $BASE"
echo "DB:   $BASE/data/tch20_ledger.db"
echo "AUTO-START: NONE"
echo "=============================================="
