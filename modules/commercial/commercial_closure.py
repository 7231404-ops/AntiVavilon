#!/usr/bin/env python3

"""
A18 Commercial Closure v1.7

FINAL REVENUE PROOF LAYER.

This module does NOT rewrite the historical ledger.

It verifies:

    RELEASE
    DEAL
    CONTRACT
    INVOICE
    PAYMENT
    RECONCILIATION
    LEDGER HASH

Then creates:

    settlement_receipt.json
    revenue_proof.json

Closure is immutable after successful creation.

Commands:

    prove RELEASE_ID
    receipt RELEASE_ID
    audit RELEASE_ID
    lock RELEASE_ID
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

BASE = (
    BASE_DIR
    / "data"
    / "market_validation"
)

RELEASE_DIR = BASE / "releases"
DEAL_DIR = BASE / "deals"
CONTRACT_DIR = BASE / "contracts"
INVOICE_DIR = BASE / "invoices"
PAYMENT_DIR = BASE / "payments"

LEDGER_FILE = (
    BASE
    / "ledger"
    / "commercial_ledger.jsonl"
)

CONTROL_DIR = (
    BASE
    / "control"
)


def utc_now() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def load(
    path: Path,
) -> dict[str, Any] | None:

    if not path.exists():
        return None

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def write_json(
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
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def money(
    value: Any,
) -> float:

    try:
        return float(value or 0)
    except Exception:
        return 0.0


def sha256_json(
    data: dict[str, Any],
) -> str:

    raw = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(
        raw
    ).hexdigest()


def path_for(
    directory: Path,
    release_id: str,
    filename: str,
) -> Path:

    return (
        directory
        / release_id
        / filename
    )


def load_objects(
    release_id: str,
) -> dict[str, dict[str, Any] | None]:

    return {
        "release": load(
            path_for(
                RELEASE_DIR,
                release_id,
                "release.json",
            )
        ),

        "deal": load(
            path_for(
                DEAL_DIR,
                release_id,
                "deal.json",
            )
        ),

        "contract": load(
            path_for(
                CONTRACT_DIR,
                release_id,
                "contract.json",
            )
        ),

        "invoice": load(
            path_for(
                INVOICE_DIR,
                release_id,
                "invoice.json",
            )
        ),

        "payment": load(
            path_for(
                PAYMENT_DIR,
                release_id,
                "payment.json",
            )
        ),
    }


def ledger_events(
    release_id: str,
) -> list[dict[str, Any]]:

    if not LEDGER_FILE.exists():
        return []

    result = []

    for line in LEDGER_FILE.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        event = json.loads(line)

        if event.get(
            "release_id"
        ) == release_id:

            result.append(event)

    return result


def verify_ledger(
    release_id: str,
) -> tuple[bool, str | None]:

    events = ledger_events(
        release_id
    )

    if not events:
        return False, None

    previous = None

    for event in events:

        stored = event.get(
            "event_hash"
        )

        if not stored:
            return False, None

        body = dict(event)

        body.pop(
            "event_hash",
            None,
        )

        calculated = sha256_json(
            body
        )

        if calculated != stored:
            return False, None

        if event.get(
            "previous_event_hash"
        ) != previous:
            return False, None

        previous = stored

    return True, previous


def validated_value(
    release: dict[str, Any],
) -> float:

    return money(
        release.get(
            "economic_value",
            {},
        ).get(
            "annual_kzt"
        )
    )


def build_proof(
    release_id: str,
) -> dict[str, Any]:

    objects = load_objects(
        release_id
    )

    release = objects["release"]
    deal = objects["deal"]
    contract = objects["contract"]
    invoice = objects["invoice"]
    payment = objects["payment"]

    if not release:
        raise RuntimeError(
            "RELEASE NOT FOUND"
        )

    if not deal:
        raise RuntimeError(
            "DEAL NOT FOUND"
        )

    if not contract:
        raise RuntimeError(
            "CONTRACT NOT FOUND"
        )

    if not invoice:
        raise RuntimeError(
            "INVOICE NOT FOUND"
        )

    if not payment:
        raise RuntimeError(
            "PAYMENT NOT FOUND"
        )

    ledger_ok, head = verify_ledger(
        release_id
    )

    if not ledger_ok:
        raise RuntimeError(
            "LEDGER VERIFICATION FAILED"
        )

    validated = validated_value(
        release
    )

    contract_value = money(
        contract.get(
            "contract_value_kzt"
        )
    )

    invoice_value = money(
        invoice.get(
            "invoice_value_kzt"
        )
    )

    paid_value = money(
        payment.get(
            "payment_received_kzt"
        )
    )

    receivable = max(
        invoice_value - paid_value,
        0,
    )

    realization_ratio = (
        paid_value
        / validated
        * 100
        if validated
        else 0
    )

    checks = {
        "release_approved":
            release.get("status")
            == "APPROVED",

        "deal_closed":
            deal.get("status")
            == "CLOSED",

        "contract_signed":
            contract.get("status")
            == "SIGNED",

        "invoice_sent":
            invoice.get("status")
            == "SENT",

        "payment_received":
            payment.get("status")
            == "RECEIVED",

        "contract_within_validated":
            contract_value <= validated,

        "invoice_within_contract":
            invoice_value <= contract_value,

        "payment_within_invoice":
            paid_value <= invoice_value,

        "zero_receivable":
            receivable == 0,

        "ledger_verified":
            ledger_ok,

        "ledger_head_present":
            bool(head),
    }

    return {
        "closure_version": "1.7",
        "release_id": release_id,

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        "proof_id":
            release.get("proof_id"),

        "commercial_chain_id":
            f"commercial_{release_id}",

        "validated_annual_value_kzt":
            validated,

        "contract_value_kzt":
            contract_value,

        "invoice_value_kzt":
            invoice_value,

        "paid_value_kzt":
            paid_value,

        "receivable_kzt":
            receivable,

        "realization_ratio_percent":
            round(
                realization_ratio,
                6,
            ),

        "states": {
            "release":
                release.get("status"),

            "deal":
                deal.get("status"),

            "contract":
                contract.get("status"),

            "invoice":
                invoice.get("status"),

            "payment":
                payment.get("status"),
        },

        "ledger": {
            "events":
                len(
                    ledger_events(
                        release_id
                    )
                ),

            "verified":
                ledger_ok,

            "head":
                head,
        },

        "checks": checks,

        "closed":
            all(
                checks.values()
            ),

        "generated_at":
            utc_now(),
    }


def prove(
    release_id: str,
) -> int:

    output_dir = (
        CONTROL_DIR
        / release_id
    )

    receipt_path = (
        output_dir
        / "settlement_receipt.json"
    )

    proof_path = (
        output_dir
        / "revenue_proof.json"
    )

    existing_proof = load(
        proof_path
    )

    if existing_proof:
        print(
            "✓ EXISTING REVENUE PROOF FOUND"
        )

        print(
            "CLOSURE IS LOCKED"
        )

        print(
            "PROOF HASH:",
            existing_proof.get(
                "proof_hash"
            ),
        )

        return audit(
            release_id
        )

    proof = build_proof(
        release_id
    )

    if not proof["closed"]:
        print(
            "❌ CLOSURE CONDITIONS NOT SATISFIED"
        )

        for name, result in proof[
            "checks"
        ].items():

            print(
                f"{'✓' if result else '✗'} "
                f"{name}"
            )

        return 2

    proof_hash = sha256_json(
        proof
    )

    proof["proof_hash"] = (
        proof_hash
    )

    receipt = {
        "receipt_version": "1.7",
        "receipt_type":
            "COMMERCIAL_SETTLEMENT",

        "release_id":
            release_id,

        "commercial_chain_id":
            proof[
                "commercial_chain_id"
            ],

        "company":
            proof["company"],

        "proof_id":
            proof["proof_id"],

        "validated_value_kzt":
            proof[
                "validated_annual_value_kzt"
            ],

        "contract_value_kzt":
            proof[
                "contract_value_kzt"
            ],

        "invoice_value_kzt":
            proof[
                "invoice_value_kzt"
            ],

        "paid_value_kzt":
            proof[
                "paid_value_kzt"
            ],

        "receivable_kzt":
            proof[
                "receivable_kzt"
            ],

        "realization_ratio_percent":
            proof[
                "realization_ratio_percent"
            ],

        "deal_status":
            proof[
                "states"
            ]["deal"],

        "contract_status":
            proof[
                "states"
            ]["contract"],

        "invoice_status":
            proof[
                "states"
            ]["invoice"],

        "payment_status":
            proof[
                "states"
            ]["payment"],

        "ledger_events":
            proof[
                "ledger"
            ]["events"],

        "ledger_head":
            proof[
                "ledger"
            ]["head"],

        "ledger_verified":
            proof[
                "ledger"
            ]["verified"],

        "revenue_realized":
            True,

        "closure_locked":
            True,

        "proof_hash":
            proof_hash,

        "issued_at":
            utc_now(),
    }

    write_json(
        proof_path,
        proof,
    )

    write_json(
        receipt_path,
        receipt,
    )

    print(
        "✓ REVENUE PROOF CREATED"
    )

    print(
        proof_path
    )

    print(
        "✓ SETTLEMENT RECEIPT CREATED"
    )

    print(
        receipt_path
    )

    print()
    print(
        "PROOF HASH:",
        proof_hash,
    )

    return 0


def audit(
    release_id: str,
) -> int:

    proof_path = (
        CONTROL_DIR
        / release_id
        / "revenue_proof.json"
    )

    receipt_path = (
        CONTROL_DIR
        / release_id
        / "settlement_receipt.json"
    )

    proof = load(
        proof_path
    )

    receipt = load(
        receipt_path
    )

    print()
    print(
        "======================================"
    )
    print(
        "A18 COMMERCIAL CLOSURE AUDIT v1.7"
    )
    print(
        "======================================"
    )

    if not proof:
        print(
            "✗ REVENUE PROOF"
        )
        return 2

    if not receipt:
        print(
            "✗ SETTLEMENT RECEIPT"
        )
        return 2

    stored_hash = proof.get(
        "proof_hash"
    )

    body = dict(proof)

    body.pop(
        "proof_hash",
        None,
    )

    calculated_hash = sha256_json(
        body
    )

    checks = {
        "REVENUE_PROOF":
            True,

        "SETTLEMENT_RECEIPT":
            True,

        "PROOF_HASH":
            calculated_hash
            == stored_hash,

        "CLOSED":
            proof.get("closed")
            is True,

        "LEDGER":
            proof.get(
                "ledger",
                {},
            ).get(
                "verified"
            )
            is True,

        "REVENUE_REALIZED":
            receipt.get(
                "revenue_realized"
            )
            is True,

        "CLOSURE_LOCK":
            receipt.get(
                "closure_locked"
            )
            is True,

        "RECEIVABLE_ZERO":
            money(
                receipt.get(
                    "receivable_kzt"
                )
            )
            == 0,
    }

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    print()

    print(
        "VALIDATED:",
        proof.get(
            "validated_annual_value_kzt"
        ),
        "₸",
    )

    print(
        "CONTRACT:",
        proof.get(
            "contract_value_kzt"
        ),
        "₸",
    )

    print(
        "INVOICE:",
        proof.get(
            "invoice_value_kzt"
        ),
        "₸",
    )

    print(
        "PAID:",
        proof.get(
            "paid_value_kzt"
        ),
        "₸",
    )

    print(
        "RECEIVABLE:",
        proof.get(
            "receivable_kzt"
        ),
        "₸",
    )

    print(
        "REALIZATION:",
        proof.get(
            "realization_ratio_percent"
        ),
        "%",
    )

    print(
        "LEDGER HEAD:",
        proof.get(
            "ledger",
            {},
        ).get(
            "head"
        ),
    )

    print()

    if all(checks.values()):

        print(
            "A18 COMMERCIAL CLOSURE: VERIFIED"
        )

        return 0

    print(
        "A18 COMMERCIAL CLOSURE: FAILED"
    )

    return 2


def receipt(
    release_id: str,
) -> int:

    path = (
        CONTROL_DIR
        / release_id
        / "settlement_receipt.json"
    )

    data = load(path)

    if not data:
        print(
            "❌ RECEIPT NOT FOUND"
        )
        return 2

    print(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0


def lock(
    release_id: str,
) -> int:

    proof_path = (
        CONTROL_DIR
        / release_id
        / "revenue_proof.json"
    )

    receipt_path = (
        CONTROL_DIR
        / release_id
        / "settlement_receipt.json"
    )

    proof = load(
        proof_path
    )

    receipt = load(
        receipt_path
    )

    if not proof or not receipt:
        print(
            "❌ CLOSURE PROOF NOT FOUND"
        )
        return 2

    if (
        proof.get("closed") is not True
        or receipt.get("closure_locked")
        is not True
    ):
        print(
            "❌ CLOSURE CONDITIONS FAILED"
        )
        return 2

    print(
        "✓ COMMERCIAL CLOSURE LOCKED"
    )

    print(
        "Release:",
        release_id,
    )

    print(
        "Proof hash:",
        proof.get(
            "proof_hash"
        ),
    )

    print(
        "Ledger head:",
        proof.get(
            "ledger",
            {},
        ).get(
            "head"
        ),
    )

    return 0


def usage():

    print(
        "commercial_closure.py "
        "prove|receipt|audit|lock "
        "RELEASE_ID"
    )


def main() -> int:

    if len(sys.argv) != 3:
        usage()
        return 1

    command = sys.argv[1]
    release_id = sys.argv[2]

    if command == "prove":
        return prove(release_id)

    if command == "receipt":
        return receipt(release_id)

    if command == "audit":
        return audit(release_id)

    if command == "lock":
        return lock(release_id)

    usage()
    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
