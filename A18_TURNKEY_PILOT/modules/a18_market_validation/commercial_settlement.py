#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

BASE = BASE_DIR / "data" / "market_validation"

LEDGER = BASE / "ledger" / "commercial_ledger.jsonl"

RELEASE_DIR = BASE / "releases"
DEAL_DIR = BASE / "deals"
CONTRACT_DIR = BASE / "contracts"
INVOICE_DIR = BASE / "invoices"
PAYMENT_DIR = BASE / "payments"
CONTROL_DIR = BASE / "control"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical(data: dict[str, Any]) -> bytes:
    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path: Path) -> dict[str, Any] | None:

    if not path.exists():
        return None

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def save(path: Path, data: dict[str, Any]) -> None:

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )


def read_events() -> list[dict[str, Any]]:

    if not LEDGER.exists():
        return []

    return [
        json.loads(line)
        for line in LEDGER.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def verify_chain() -> bool:

    previous = None

    for event in read_events():

        stored = event.get("event_hash")

        if not stored:
            return False

        body = dict(event)

        body.pop(
            "event_hash",
            None,
        )

        calculated = digest(
            canonical(body)
        )

        if calculated != stored:
            return False

        if (
            event.get(
                "previous_event_hash"
            )
            != previous
        ):
            return False

        previous = stored

    return True


def append_event(
    release_id: str,
    event: str,
    object_id: str,
    from_status: str | None,
    to_status: str,
    value: dict[str, Any],
) -> dict[str, Any]:

    body = {
        "event_version": "1.0",
        "event_id":
            "evt_"
            + datetime.now(
                timezone.utc
            ).strftime(
                "%Y%m%d%H%M%S%f"
            ),
        "timestamp": now(),
        "chain_id":
            f"commercial_{release_id}",
        "release_id": release_id,
        "proof_id": None,
        "object_id": object_id,
        "event": event,
        "from_status": from_status,
        "to_status": to_status,
        "value_snapshot": value,
        "actor":
            "A18.COMMERCIAL_SETTLEMENT",
        "previous_event_hash":
            (
                read_events()[-1]["event_hash"]
                if read_events()
                else None
            ),
    }

    body["event_hash"] = digest(
        canonical(body)
    )

    with LEDGER.open(
        "a",
        encoding="utf-8",
    ) as f:

        f.write(
            json.dumps(
                body,
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n"
        )

    return body


def release(
    release_id: str,
) -> dict[str, Any]:

    data = load(
        RELEASE_DIR
        / release_id
        / "release.json"
    )

    if not data:
        raise SystemExit(
            "❌ RELEASE NOT FOUND"
        )

    return data


def deal(
    release_id: str,
) -> dict[str, Any]:

    data = load(
        DEAL_DIR
        / release_id
        / "deal.json"
    )

    if not data:
        raise SystemExit(
            "❌ DEAL NOT FOUND"
        )

    return data


def validated_value(
    release_id: str,
) -> float:

    r = release(release_id)

    return float(
        r.get(
            "economic_value",
            {},
        ).get(
            "annual_kzt",
            0,
        )
        or 0
    )


def update_deal(
    release_id: str,
    status: str,
) -> dict[str, Any]:

    path = (
        DEAL_DIR
        / release_id
        / "deal.json"
    )

    data = deal(release_id)

    data["status"] = status
    data["updated_at"] = now()

    save(path, data)

    return data


def win(
    release_id: str,
) -> int:

    data = deal(release_id)

    current = data.get("status")

    if current != "NEGOTIATION":
        print(
            f"❌ DEAL_WON BLOCKED: "
            f"{current}"
        )
        return 2

    update_deal(
        release_id,
        "WON",
    )

    append_event(
        release_id,
        "DEAL_WON",
        data["deal_id"],
        "NEGOTIATION",
        "WON",
        {
            "validated_annual_value_kzt":
                validated_value(
                    release_id
                )
        },
    )

    print("✓ DEAL WON")
    return 0


def contract(
    release_id: str,
    amount: float,
) -> int:

    d = deal(release_id)

    if d.get("status") != "WON":
        print(
            "❌ CONTRACT BLOCKED: "
            "DEAL NOT WON"
        )
        return 2

    limit = validated_value(
        release_id
    )

    if amount <= 0:
        print(
            "❌ CONTRACT VALUE INVALID"
        )
        return 2

    if amount > limit:
        print(
            "❌ CONTRACT EXCEEDS "
            "VALIDATED VALUE"
        )
        return 2

    path = (
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    if path.exists():
        print(
            "❌ CONTRACT ALREADY EXISTS"
        )
        return 2

    data = {
        "release_id": release_id,
        "contract_id":
            f"contract_{release_id}",
        "status": "DRAFT",
        "contract_value_kzt": amount,
        "validated_annual_value_kzt":
            limit,
        "created_at": now(),
    }

    save(path, data)

    append_event(
        release_id,
        "CONTRACT_CREATED",
        data["contract_id"],
        None,
        "DRAFT",
        {
            "contract_value_kzt":
                amount
        },
    )

    print("✓ CONTRACT CREATED")
    return 0


def sign(
    release_id: str,
) -> int:

    path = (
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    data = load(path)

    if not data:
        print("❌ CONTRACT NOT FOUND")
        return 2

    if data.get("status") != "DRAFT":
        print("❌ CONTRACT SIGN GUARD")
        return 2

    data["status"] = "SIGNED"
    data["signed_at"] = now()

    save(path, data)

    append_event(
        release_id,
        "CONTRACT_SIGNED",
        data["contract_id"],
        "DRAFT",
        "SIGNED",
        {
            "contract_value_kzt":
                data[
                    "contract_value_kzt"
                ]
        },
    )

    print("✓ CONTRACT SIGNED")
    return 0


def invoice(
    release_id: str,
) -> int:

    contract_path = (
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    contract_data = load(
        contract_path
    )

    if not contract_data:
        print("❌ CONTRACT NOT FOUND")
        return 2

    if contract_data.get(
        "status"
    ) != "SIGNED":

        print(
            "❌ INVOICE BLOCKED: "
            "CONTRACT NOT SIGNED"
        )
        return 2

    path = (
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    if path.exists():
        print("❌ INVOICE EXISTS")
        return 2

    amount = float(
        contract_data[
            "contract_value_kzt"
        ]
    )

    data = {
        "release_id": release_id,
        "invoice_id":
            f"invoice_{release_id}",
        "status": "CREATED",
        "invoice_value_kzt": amount,
        "created_at": now(),
    }

    save(path, data)

    append_event(
        release_id,
        "INVOICE_CREATED",
        data["invoice_id"],
        None,
        "CREATED",
        {
            "invoice_value_kzt":
                amount
        },
    )

    print("✓ INVOICE CREATED")
    return 0


def send_invoice(
    release_id: str,
) -> int:

    path = (
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    data = load(path)

    if not data:
        print("❌ INVOICE NOT FOUND")
        return 2

    if data.get("status") != "CREATED":
        print("❌ INVOICE SEND GUARD")
        return 2

    data["status"] = "SENT"
    data["sent_at"] = now()

    save(path, data)

    append_event(
        release_id,
        "INVOICE_SENT",
        data["invoice_id"],
        "CREATED",
        "SENT",
        {
            "invoice_value_kzt":
                data[
                    "invoice_value_kzt"
                ]
        },
    )

    print("✓ INVOICE SENT")
    return 0


def payment(
    release_id: str,
    amount: float,
) -> int:

    invoice_path = (
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    invoice_data = load(
        invoice_path
    )

    if not invoice_data:
        print("❌ INVOICE NOT FOUND")
        return 2

    if invoice_data.get("status") != "SENT":
        print(
            "❌ PAYMENT BLOCKED: "
            "INVOICE NOT SENT"
        )
        return 2

    invoice_value = float(
        invoice_data[
            "invoice_value_kzt"
        ]
    )

    if amount <= 0:
        print("❌ PAYMENT INVALID")
        return 2

    if amount > invoice_value:
        print(
            "❌ PAYMENT EXCEEDS INVOICE"
        )
        return 2

    payment_path = (
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    if payment_path.exists():
        print(
            "❌ PAYMENT ALREADY EXISTS"
        )
        return 2

    data = {
        "release_id": release_id,
        "payment_id":
            f"payment_{release_id}",
        "status": "RECEIVED",
        "payment_received_kzt":
            amount,
        "invoice_value_kzt":
            invoice_value,
        "received_at": now(),
    }

    save(
        payment_path,
        data,
    )

    append_event(
        release_id,
        "PAYMENT_RECEIVED",
        data["payment_id"],
        None,
        "RECEIVED",
        {
            "payment_received_kzt":
                amount,
            "invoice_value_kzt":
                invoice_value,
        },
    )

    print("✓ PAYMENT RECEIVED")
    return 0


def close(
    release_id: str,
) -> int:

    payment_data = load(
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    invoice_data = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    d = deal(release_id)

    if not payment_data:
        print(
            "❌ CLOSE BLOCKED: "
            "PAYMENT MISSING"
        )
        return 2

    if not invoice_data:
        print(
            "❌ CLOSE BLOCKED: "
            "INVOICE MISSING"
        )
        return 2

    paid = float(
        payment_data[
            "payment_received_kzt"
        ]
    )

    invoice_value = float(
        invoice_data[
            "invoice_value_kzt"
        ]
    )

    if paid < invoice_value:
        print(
            "❌ CLOSE BLOCKED: "
            "PAYMENT INCOMPLETE"
        )
        return 2

    if d.get("status") != "WON":
        print(
            "❌ CLOSE BLOCKED: "
            f"DEAL STATE={d.get('status')}"
        )
        return 2

    update_deal(
        release_id,
        "CLOSED",
    )

    append_event(
        release_id,
        "DEAL_CLOSED",
        d["deal_id"],
        "WON",
        "CLOSED",
        {
            "invoice_value_kzt":
                invoice_value,
            "payment_received_kzt":
                paid,
        },
    )

    print("✓ DEAL CLOSED")
    return 0


def reconcile(
    release_id: str,
) -> int:

    r = release(release_id)

    validated = validated_value(
        release_id
    )

    contract_data = load(
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    invoice_data = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    payment_data = load(
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    contract_value = float(
        (
            contract_data or {}
        ).get(
            "contract_value_kzt",
            0,
        )
        or 0
    )

    invoice_value = float(
        (
            invoice_data or {}
        ).get(
            "invoice_value_kzt",
            0,
        )
        or 0
    )

    paid = float(
        (
            payment_data or {}
        ).get(
            "payment_received_kzt",
            0,
        )
        or 0
    )

    receivable = max(
        invoice_value - paid,
        0,
    )

    print()
    print(
        "======================================"
    )
    print(
        "A18 MONEY RECONCILIATION v1.6"
    )
    print(
        "======================================"
    )

    print(
        "VALIDATED VALUE:",
        f"{validated:,.2f} ₸"
    )

    print(
        "CONTRACT:",
        f"{contract_value:,.2f} ₸"
    )

    print(
        "INVOICE:",
        f"{invoice_value:,.2f} ₸"
    )

    print(
        "PAID:",
        f"{paid:,.2f} ₸"
    )

    print(
        "RECEIVABLE:",
        f"{receivable:,.2f} ₸"
    )

    checks = {
        "CONTRACT <= VALIDATED":
            contract_value <= validated,

        "INVOICE <= CONTRACT":
            invoice_value <= contract_value,

        "PAYMENT <= INVOICE":
            paid <= invoice_value,

        "CHAIN":
            verify_chain(),
    }

    for name, ok in checks.items():

        print(
            f"{'✓' if ok else '✗'} {name}"
        )

    if not all(checks.values()):
        print(
            "❌ RECONCILIATION FAILED"
        )
        return 2

    print(
        "✓ RECONCILIATION PASS"
    )

    return 0


def project(
    release_id: str,
) -> int:

    r = release(release_id)
    d = deal(release_id)

    contract_data = load(
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    invoice_data = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    payment_data = load(
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    output = {
        "control_plane_version": "1.6",
        "release_id": release_id,
        "company":
            r.get("company"),
        "process":
            r.get("process"),
        "validated_annual_value_kzt":
            validated_value(
                release_id
            ),
        "states": {
            "release":
                r.get("status"),
            "deal":
                d.get("status"),
            "contract":
                (
                    contract_data or {}
                ).get("status"),
            "invoice":
                (
                    invoice_data or {}
                ).get("status"),
            "payment":
                (
                    payment_data or {}
                ).get("status"),
        },
        "values": {
            "contract_kzt":
                (
                    contract_data or {}
                ).get(
                    "contract_value_kzt"
                ),
            "invoice_kzt":
                (
                    invoice_data or {}
                ).get(
                    "invoice_value_kzt"
                ),
            "paid_kzt":
                (
                    payment_data or {}
                ).get(
                    "payment_received_kzt"
                ),
        },
        "ledger_events":
            len(read_events()),
        "ledger_verified":
            verify_chain(),
    }

    path = (
        CONTROL_DIR
        / release_id
        / "commercial_state.json"
    )

    save(path, output)

    print(
        "✓ STATE PROJECTION UPDATED"
    )

    print(path)

    return 0


def audit(
    release_id: str,
) -> int:

    r = release(release_id)
    d = deal(release_id)

    contract_data = load(
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    invoice_data = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    payment_data = load(
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    checks = {
        "RELEASE_APPROVED":
            r.get("status") == "APPROVED",

        "DEAL_CLOSED":
            d.get("status") == "CLOSED",

        "CONTRACT_SIGNED":
            (
                contract_data or {}
            ).get("status") == "SIGNED",

        "INVOICE_SENT":
            (
                invoice_data or {}
            ).get("status") == "SENT",

        "PAYMENT_RECEIVED":
            (
                payment_data or {}
            ).get("status") == "RECEIVED",

        "CHAIN":
            verify_chain(),
    }

    for name, ok in checks.items():

        print(
            f"{'✓' if ok else '✗'} {name}"
        )

    if all(checks.values()):
        print(
            "A18 SETTLEMENT: VERIFIED"
        )
        return 0

    print(
        "A18 SETTLEMENT: NOT CLOSED"
    )
    return 2


def usage():

    print(
        "commercial_settlement.py "
        "win|contract|sign|invoice|send-invoice|"
        "payment|close|reconcile|project|audit "
        "RELEASE_ID [AMOUNT]"
    )


def main() -> int:

    if len(sys.argv) < 3:
        usage()
        return 1

    command = sys.argv[1]
    release_id = sys.argv[2]

    if command == "win":
        return win(release_id)

    if command == "contract":

        if len(sys.argv) != 4:
            return 1

        return contract(
            release_id,
            float(sys.argv[3]),
        )

    if command == "sign":
        return sign(release_id)

    if command == "invoice":
        return invoice(release_id)

    if command == "send-invoice":
        return send_invoice(release_id)

    if command == "payment":

        if len(sys.argv) != 4:
            return 1

        return payment(
            release_id,
            float(sys.argv[3]),
        )

    if command == "close":
        return close(release_id)

    if command == "reconcile":
        return reconcile(release_id)

    if command == "project":
        return project(release_id)

    if command == "audit":
        return audit(release_id)

    usage()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
