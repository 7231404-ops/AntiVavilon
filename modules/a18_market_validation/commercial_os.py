#!/usr/bin/env python3

"""
A18 Commercial Control Plane v1.4

READ / OBSERVE / PROJECT ONLY.

Source of truth:

    APPROVED RELEASE
    COMMERCIAL LEDGER

Projection:

    COMMERCIAL STATE

No commercial mutation is performed here.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

BASE = (
    BASE_DIR
    / "data"
    / "market_validation"
)

LEDGER = (
    BASE
    / "ledger"
    / "commercial_ledger.jsonl"
)


def load(path: Path):

    if not path.exists():
        return None

    try:

        return json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

    except Exception:

        return None


def path_for(
    directory: str,
    release_id: str,
    filename: str,
) -> Path:

    return (
        BASE
        / directory
        / release_id
        / filename
    )


def chain(release_id: str):

    return {
        "release":
            load(
                path_for(
                    "releases",
                    release_id,
                    "release.json",
                )
            ),

        "delivery":
            load(
                path_for(
                    "deliveries",
                    release_id,
                    "delivery.json",
                )
            ),

        "deal":
            load(
                path_for(
                    "deals",
                    release_id,
                    "deal.json",
                )
            ),

        "contract":
            load(
                path_for(
                    "contracts",
                    release_id,
                    "contract.json",
                )
            ),

        "invoice":
            load(
                path_for(
                    "invoices",
                    release_id,
                    "invoice.json",
                )
            ),

        "payment":
            load(
                path_for(
                    "payments",
                    release_id,
                    "payment.json",
                )
            ),
    }


def events(
    release_id: str,
):

    if not LEDGER.exists():
        return []

    result = []

    for line in LEDGER.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        event = json.loads(line)

        if (
            event.get(
                "release_id"
            )
            == release_id
        ):

            result.append(event)

    return result


def verify(
    release_id: str,
):

    selected = events(
        release_id
    )

    if not selected:
        return False

    previous = None

    for event in selected:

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

        calculated = hashlib.sha256(
            json.dumps(
                body,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()

        if calculated != stored:
            return False

        if event.get(
            "previous_event_hash"
        ) != previous:
            return False

        previous = stored

    return True


def value(
    release: dict[str, Any],
):

    validated = release.get(
        "validated_result",
        {}
    )

    economic = release.get(
        "economic_value",
        {}
    )

    return {
        "improvement_percent":
            validated.get(
                "improvement_percent"
            ),

        "monthly_kzt":
            economic.get(
                "monthly_kzt"
            ),

        "annual_kzt":
            economic.get(
                "annual_kzt"
            ),
    }


def money(v):

    try:
        return float(v or 0)
    except Exception:
        return 0.0


def cmd_status(
    release_id: str,
):

    c = chain(release_id)

    release = c["release"]

    if not release:
        raise SystemExit(
            "❌ RELEASE NOT FOUND"
        )

    v = value(release)

    print()
    print("======================================")
    print("A18 COMMERCIAL CONTROL v1.4")
    print("======================================")

    print()
    print("CLIENT:", release.get("company"))
    print("PROCESS:", release.get("process"))
    print(
        "CHAIN:",
        f"commercial_{release_id}",
    )
    print(
        "PROOF:",
        release.get("proof_id"),
    )

    print()
    print(
        "IMPROVEMENT:",
        f"{float(v['improvement_percent']):.3f} %",
    )

    print(
        "MONTHLY:",
        f"{money(v['monthly_kzt']):,.2f} ₸",
    )

    print(
        "ANNUAL:",
        f"{money(v['annual_kzt']):,.2f} ₸",
    )

    print()
    print("COMMERCIAL STATE")

    for name in (
        "release",
        "delivery",
        "deal",
        "contract",
        "invoice",
        "payment",
    ):

        print(
            f"{name.upper():10}:",
            (
                c[name] or {}
            ).get(
                "status",
                "—",
            ),
        )

    print()
    print(
        "LEDGER EVENTS:",
        len(
            events(release_id)
        ),
    )

    print(
        "HASH CHAIN:",
        "VERIFIED"
        if verify(release_id)
        else "FAILED",
    )


def cmd_timeline(
    release_id: str,
):

    selected = events(
        release_id
    )

    print()
    print("======================================")
    print("A18 COMMERCIAL TIMELINE v1.4")
    print("======================================")

    for index, event in enumerate(
        selected,
        start=1,
    ):

        print(
            f"{index:02d}",
            event.get("event"),
        )

        print(
            "    ",
            event.get("from_status"),
            "→",
            event.get("to_status"),
        )

        print(
            "    object:",
            event.get("object_id"),
        )


def cmd_finance(
    release_id: str,
):

    c = chain(release_id)

    contract = c["contract"] or {}
    invoice = c["invoice"] or {}
    payment = c["payment"] or {}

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

    paid = money(
        payment.get(
            "payment_received_kzt"
        )
    )

    receivable = max(
        invoice_value - paid,
        0,
    )

    completion = (
        paid / invoice_value * 100
        if invoice_value
        else 0
    )

    annual = money(
        (
            c["release"] or {}
        ).get(
            "economic_value",
            {},
        ).get(
            "annual_kzt"
        )
    )

    print()
    print("======================================")
    print("A18 COMMERCIAL FINANCE v1.4")
    print("======================================")

    print(
        "VALIDATED ANNUAL VALUE:",
        f"{annual:,.2f} ₸",
    )

    print(
        "CONTRACT:",
        f"{contract_value:,.2f} ₸",
    )

    print(
        "INVOICE:",
        f"{invoice_value:,.2f} ₸",
    )

    print(
        "PAID:",
        f"{paid:,.2f} ₸",
    )

    print(
        "RECEIVABLE:",
        f"{receivable:,.2f} ₸",
    )

    print(
        "PAYMENT COMPLETION:",
        f"{completion:.2f} %",
    )


def cmd_audit(
    release_id: str,
):

    c = chain(release_id)

    release = c["release"]
    delivery = c["delivery"]
    deal = c["deal"]

    checks = {}

    checks["RELEASE"] = release is not None

    checks["RELEASE_APPROVED"] = (
        release is not None
        and release.get("status")
        == "APPROVED"
    )

    checks["DELIVERY"] = (
        delivery is not None
    )

    checks["DEAL"] = (
        deal is not None
    )

    if release:

        checks["VALUE_DEFINED"] = bool(
            value(release)
        )

    if delivery and release:

        checks["DELIVERY_VALUE"] = (
            delivery.get(
                "commercial_value"
            )
            == value(release)
        )

    if deal and release:

        checks["DEAL_VALUE"] = (
            deal.get(
                "commercial_value"
            )
            == value(release)
        )

    checks["LEDGER"] = bool(
        events(release_id)
    )

    checks["HASH_CHAIN"] = verify(
        release_id
    )

    print()
    print("======================================")
    print("A18 COMMERCIAL AUDIT v1.4")
    print("======================================")

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} {name}"
        )

    print()

    if all(checks.values()):

        print(
            "A18 CONTROL PLANE: VERIFIED"
        )

        return 0

    print(
        "A18 CONTROL PLANE: FAILED"
    )

    return 2


def cmd_export(
    release_id: str,
):

    c = chain(release_id)

    release = c["release"]

    if not release:
        raise SystemExit(
            "❌ RELEASE NOT FOUND"
        )

    output = {

        "control_plane_version":
            "1.4",

        "release_id":
            release_id,

        "commercial_chain_id":
            f"commercial_{release_id}",

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        "proof_id":
            release.get("proof_id"),

        "value":
            value(release),

        "states": {
            name:
                (
                    c[name] or {}
                ).get(
                    "status"
                )
                for name in (
                    "release",
                    "delivery",
                    "deal",
                    "contract",
                    "invoice",
                    "payment",
                )
        },

        "ledger_events":
            len(
                events(release_id)
            ),

        "ledger_verified":
            verify(
                release_id
            ),
    }

    output_path = (
        BASE
        / "control"
        / release_id
        / "commercial_state.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(
        "✓ COMMERCIAL STATE PROJECTION UPDATED"
    )

    print(output_path)


def main():

    if len(sys.argv) != 3:

        print(
            "Usage:"
        )

        print(
            "commercial_os.py "
            "status|timeline|finance|audit|export "
            "RELEASE_ID"
        )

        return 1

    command = sys.argv[1]
    release_id = sys.argv[2]

    if command == "status":
        cmd_status(release_id)
        return 0

    if command == "timeline":
        cmd_timeline(release_id)
        return 0

    if command == "finance":
        cmd_finance(release_id)
        return 0

    if command == "audit":
        return cmd_audit(release_id)

    if command == "export":
        cmd_export(release_id)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
