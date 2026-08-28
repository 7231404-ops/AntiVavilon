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


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path: Path) -> dict[str, Any] | None:

    if not path.exists():
        return None

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def save(
    path: Path,
    data: dict[str, Any],
) -> None:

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


def events() -> list[dict[str, Any]]:

    if not LEDGER.exists():
        return []

    result = []

    for line in LEDGER.read_text(
        encoding="utf-8"
    ).splitlines():

        if line.strip():
            result.append(
                json.loads(line)
            )

    return result


def last_hash() -> str | None:

    items = events()

    if not items:
        return None

    return items[-1].get(
        "event_hash"
    )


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
        "event_id": (
            "evt_"
            + datetime.now(
                timezone.utc
            ).strftime(
                "%Y%m%d%H%M%S%f"
            )
        ),
        "timestamp": now(),
        "chain_id": (
            f"commercial_{release_id}"
        ),
        "release_id": release_id,
        "proof_id": None,
        "object_id": object_id,
        "event": event,
        "from_status": from_status,
        "to_status": to_status,
        "value_snapshot": value,
        "actor": "A18.COMMERCIAL_EXECUTION",
        "previous_event_hash": last_hash(),
    }

    body["event_hash"] = sha256(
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

    path = (
        RELEASE_DIR
        / release_id
        / "release.json"
    )

    data = load(path)

    if not data:
        raise SystemExit(
            "❌ RELEASE NOT FOUND"
        )

    return data


def deal(
    release_id: str,
) -> dict[str, Any]:

    path = (
        DEAL_DIR
        / release_id
        / "deal.json"
    )

    data = load(path)

    if not data:
        raise SystemExit(
            "❌ DEAL NOT FOUND"
        )

    return data


def validated_value(
    release_data: dict[str, Any],
) -> float:

    return float(
        release_data.get(
            "economic_value",
            {},
        ).get(
            "annual_kzt",
            0,
        )
        or 0
    )


def current_deal_status(
    release_id: str,
) -> str:

    data = deal(release_id)

    return str(
        data.get(
            "status"
        )
    )


def latest_event_for(
    release_id: str,
    object_id: str,
) -> dict[str, Any] | None:

    result = None

    for event in events():

        if (
            event.get("release_id")
            == release_id
            and event.get("object_id")
            == object_id
        ):
            result = event

    return result


def create_contract(
    release_id: str,
    contract_value: float,
) -> int:

    release_data = release(
        release_id
    )

    approved_value = validated_value(
        release_data
    )

    if contract_value <= 0:
        print(
            "❌ CONTRACT VALUE MUST BE > 0"
        )
        return 2

    if contract_value > approved_value:
        print(
            "❌ CONTRACT VALUE EXCEEDS "
            "VALIDATED ANNUAL VALUE"
        )
        print(
            "Validated:",
            approved_value,
        )
        print(
            "Requested:",
            contract_value,
        )
        return 2

    status = current_deal_status(
        release_id
    )

    if status != "WON":
        print(
            f"❌ CONTRACT BLOCKED: "
            f"DEAL STATUS = {status}"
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
        "contract_value_kzt":
            contract_value,
        "validated_annual_value_kzt":
            approved_value,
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
                contract_value,
            "validated_annual_value_kzt":
                approved_value,
        },
    )

    print(
        "✓ CONTRACT CREATED"
    )

    return 0


def sign_contract(
    release_id: str,
) -> int:

    path = (
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    contract = load(path)

    if not contract:
        print(
            "❌ CONTRACT NOT FOUND"
        )
        return 2

    if contract.get("status") != "DRAFT":
        print(
            "❌ CONTRACT SIGN GUARD"
        )
        return 2

    contract["status"] = "SIGNED"
    contract["signed_at"] = now()

    save(
        path,
        contract,
    )

    append_event(
        release_id,
        "CONTRACT_SIGNED",
        contract["contract_id"],
        "DRAFT",
        "SIGNED",
        {
            "contract_value_kzt":
                contract[
                    "contract_value_kzt"
                ]
        },
    )

    print(
        "✓ CONTRACT SIGNED"
    )

    return 0


def create_invoice(
    release_id: str,
) -> int:

    contract_path = (
        CONTRACT_DIR
        / release_id
        / "contract.json"
    )

    contract = load(
        contract_path
    )

    if not contract:
        print(
            "❌ CONTRACT NOT FOUND"
        )
        return 2

    if contract.get("status") != "SIGNED":
        print(
            "❌ INVOICE BLOCKED: "
            "CONTRACT NOT SIGNED"
        )
        return 2

    invoice_path = (
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    if invoice_path.exists():
        print(
            "❌ INVOICE ALREADY EXISTS"
        )
        return 2

    value = float(
        contract[
            "contract_value_kzt"
        ]
    )

    invoice = {
        "release_id": release_id,
        "invoice_id":
            f"invoice_{release_id}",
        "status": "CREATED",
        "invoice_value_kzt": value,
        "created_at": now(),
    }

    save(
        invoice_path,
        invoice,
    )

    append_event(
        release_id,
        "INVOICE_CREATED",
        invoice["invoice_id"],
        None,
        "CREATED",
        {
            "invoice_value_kzt":
                value
        },
    )

    print(
        "✓ INVOICE CREATED"
    )

    return 0


def send_invoice(
    release_id: str,
) -> int:

    path = (
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    invoice = load(path)

    if not invoice:
        print(
            "❌ INVOICE NOT FOUND"
        )
        return 2

    if invoice.get("status") != "CREATED":
        print(
            "❌ INVOICE SEND GUARD"
        )
        return 2

    invoice["status"] = "SENT"
    invoice["sent_at"] = now()

    save(
        path,
        invoice,
    )

    append_event(
        release_id,
        "INVOICE_SENT",
        invoice["invoice_id"],
        "CREATED",
        "SENT",
        {
            "invoice_value_kzt":
                invoice[
                    "invoice_value_kzt"
                ]
        },
    )

    print(
        "✓ INVOICE SENT"
    )

    return 0


def receive_payment(
    release_id: str,
    amount: float,
) -> int:

    invoice = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    if not invoice:
        print(
            "❌ INVOICE NOT FOUND"
        )
        return 2

    if invoice.get("status") != "SENT":
        print(
            "❌ PAYMENT BLOCKED: "
            "INVOICE NOT SENT"
        )
        return 2

    invoice_value = float(
        invoice[
            "invoice_value_kzt"
        ]
    )

    if amount <= 0:
        print(
            "❌ PAYMENT MUST BE > 0"
        )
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

    payment = {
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
        payment,
    )

    append_event(
        release_id,
        "PAYMENT_RECEIVED",
        payment["payment_id"],
        "SENT",
        "RECEIVED",
        {
            "payment_received_kzt":
                amount,
            "invoice_value_kzt":
                invoice_value,
        },
    )

    print(
        "✓ PAYMENT RECEIVED"
    )

    return 0


def close_deal(
    release_id: str,
) -> int:

    payment = load(
        PAYMENT_DIR
        / release_id
        / "payment.json"
    )

    invoice = load(
        INVOICE_DIR
        / release_id
        / "invoice.json"
    )

    if not payment or not invoice:
        print(
            "❌ CLOSE BLOCKED: "
            "PAYMENT/INVOICE MISSING"
        )
        return 2

    paid = float(
        payment[
            "payment_received_kzt"
        ]
    )

    invoice_value = float(
        invoice[
            "invoice_value_kzt"
        ]
    )

    if paid < invoice_value:
        print(
            "❌ CLOSE BLOCKED: "
            "PAYMENT INCOMPLETE"
        )
        return 2

    object_id = (
        f"deal_{release_id}"
    )

    previous = latest_event_for(
        release_id,
        object_id,
    )

    current = (
        previous.get("to_status")
        if previous
        else None
    )

    if current not in (
        "WON",
        "PAID",
    ):
        print(
            "❌ CLOSE BLOCKED: "
            f"DEAL STATE = {current}"
        )
        return 2

    append_event(
        release_id,
        "DEAL_CLOSED",
        object_id,
        current,
        "CLOSED",
        {
            "invoice_value_kzt":
                invoice_value,
            "payment_received_kzt":
                paid,
        },
    )

    print(
        "✓ DEAL CLOSED"
    )

    return 0


def win_deal(
    release_id: str,
) -> int:

    status = current_deal_status(
        release_id
    )

    if status != "NEGOTIATION":
        print(
            f"❌ DEAL_WON BLOCKED: "
            f"STATE = {status}"
        )
        return 2

    object_id = (
        f"deal_{release_id}"
    )

    append_event(
        release_id,
        "DEAL_WON",
        object_id,
        "NEGOTIATION",
        "WON",
        {
            "validated_annual_value_kzt":
                validated_value(
                    release(release_id)
                )
        },
    )

    print(
        "✓ DEAL WON"
    )

    return 0


def audit(
    release_id: str,
) -> int:

    release_data = release(
        release_id
    )

    checks = {}

    checks[
        "RELEASE"
    ] = release_data is not None

    checks[
        "VALIDATED_VALUE"
    ] = (
        validated_value(
            release_data
        ) > 0
    )

    checks[
        "LEDGER"
    ] = bool(
        events()
    )

    checks[
        "CHAIN"
    ] = verify_chain()

    for name, ok in checks.items():

        print(
            f"{'✓' if ok else '✗'} {name}"
        )

    if all(checks.values()):

        print(
            "A18 EXECUTION: VERIFIED"
        )

        return 0

    print(
        "A18 EXECUTION: FAILED"
    )

    return 2


def verify_chain() -> bool:

    previous = None

    for event in events():

        stored = event.get(
            "event_hash"
        )

        if not stored:
            return False

        body = dict(event)

        body.pop(
            "event_hash",
            None,
        )

        calculated = sha256(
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


def usage():

    print(
        "Usage:"
    )

    print(
        "commercial_execution.py "
        "win|contract|sign|invoice|send-invoice|"
        "payment|close|audit RELEASE_ID [AMOUNT]"
    )


def main() -> int:

    if len(sys.argv) < 3:
        usage()
        return 1

    command = sys.argv[1]
    release_id = sys.argv[2]

    if command == "win":
        return win_deal(
            release_id
        )

    if command == "contract":

        if len(sys.argv) != 4:
            return 1

        return create_contract(
            release_id,
            float(sys.argv[3]),
        )

    if command == "sign":
        return sign_contract(
            release_id
        )

    if command == "invoice":
        return create_invoice(
            release_id
        )

    if command == "send-invoice":
        return send_invoice(
            release_id
        )

    if command == "payment":

        if len(sys.argv) != 4:
            return 1

        return receive_payment(
            release_id,
            float(sys.argv[3]),
        )

    if command == "close":
        return close_deal(
            release_id
        )

    if command == "audit":
        return audit(
            release_id
        )

    usage()
    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
