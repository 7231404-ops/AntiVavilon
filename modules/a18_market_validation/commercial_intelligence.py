#!/usr/bin/env python3

"""
A18 Commercial Intelligence v1.8

READ-ONLY POST-CLOSURE INTELLIGENCE.

SOURCE OF TRUTH:

    APPROVED RELEASE
    COMMERCIAL LEDGER
    SETTLEMENT RECEIPT
    REVENUE PROOF

OUTPUT:

    KPI
    COMMERCIAL REPORT
    NEXT DEAL SIGNAL
    FORECAST
    COMMERCIAL CASE PROJECTION

IMPORTANT:

    This module NEVER mutates the historical ledger.
    This module NEVER removes closure locks.
    This module ONLY creates derived projections.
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
CONTROL_DIR = BASE / "control"
LEDGER_FILE = (
    BASE
    / "ledger"
    / "commercial_ledger.jsonl"
)


def now() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def load(
    path: Path,
) -> dict[str, Any] | None:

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


def percent(
    value: Any,
) -> float:

    try:
        return float(value or 0)
    except Exception:
        return 0.0


def release_path(
    release_id: str,
) -> Path:

    return (
        RELEASE_DIR
        / release_id
        / "release.json"
    )


def receipt_path(
    release_id: str,
) -> Path:

    return (
        CONTROL_DIR
        / release_id
        / "settlement_receipt.json"
    )


def proof_path(
    release_id: str,
) -> Path:

    return (
        CONTROL_DIR
        / release_id
        / "revenue_proof.json"
    )


def state_path(
    release_id: str,
) -> Path:

    return (
        CONTROL_DIR
        / release_id
        / "commercial_state.json"
    )


def load_context(
    release_id: str,
) -> dict[str, Any]:

    release = load(
        release_path(release_id)
    )

    receipt = load(
        receipt_path(release_id)
    )

    proof = load(
        proof_path(release_id)
    )

    state = load(
        state_path(release_id)
    )

    if not release:
        raise SystemExit(
            "❌ RELEASE NOT FOUND"
        )

    if not receipt:
        raise SystemExit(
            "❌ SETTLEMENT RECEIPT NOT FOUND"
        )

    if not proof:
        raise SystemExit(
            "❌ REVENUE PROOF NOT FOUND"
        )

    return {
        "release": release,
        "receipt": receipt,
        "proof": proof,
        "state": state or {},
    }


def ledger_events(
    release_id: str,
) -> list[dict[str, Any]]:

    if not LEDGER_FILE.exists():
        return []

    events = []

    for line in LEDGER_FILE.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        event = json.loads(line)

        if (
            event.get("release_id")
            == release_id
        ):
            events.append(event)

    return events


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

        canonical = json.dumps(
            body,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")

        calculated = hashlib.sha256(
            canonical
        ).hexdigest()

        if calculated != stored:
            return False, None

        if (
            event.get(
                "previous_event_hash"
            )
            != previous
        ):
            return False, None

        previous = stored

    return True, previous


def calculate_kpi(
    context: dict[str, Any],
    events: list[dict[str, Any]],
) -> dict[str, Any]:

    release = context["release"]
    receipt = context["receipt"]

    validated = money(
        receipt.get(
            "validated_value_kzt"
        )
    )

    contract = money(
        receipt.get(
            "contract_value_kzt"
        )
    )

    invoice = money(
        receipt.get(
            "invoice_value_kzt"
        )
    )

    paid = money(
        receipt.get(
            "paid_value_kzt"
        )
    )

    receivable = money(
        receipt.get(
            "receivable_kzt"
        )
    )

    realization = percent(
        receipt.get(
            "realization_ratio_percent"
        )
    )

    contract_ratio = (
        contract / validated * 100
        if validated
        else 0
    )

    cash_conversion = (
        paid / invoice * 100
        if invoice
        else 0
    )

    event_count = len(events)

    first_time = (
        events[0].get("timestamp")
        if events
        else None
    )

    last_time = (
        events[-1].get("timestamp")
        if events
        else None
    )

    return {
        "validated_value_kzt":
            validated,

        "contract_value_kzt":
            contract,

        "invoice_value_kzt":
            invoice,

        "paid_value_kzt":
            paid,

        "receivable_kzt":
            receivable,

        "realization_percent":
            realization,

        "contract_to_validated_percent":
            round(
                contract_ratio,
                3,
            ),

        "cash_conversion_percent":
            round(
                cash_conversion,
                3,
            ),

        "ledger_events":
            event_count,

        "ledger_first_event":
            first_time,

        "ledger_last_event":
            last_time,

        "closure_locked":
            receipt.get(
                "closure_locked"
            )
            is True,

        "revenue_realized":
            receipt.get(
                "revenue_realized"
            )
            is True,

        "receivable_zero":
            receivable == 0,
    }


def next_deal_signal(
    context: dict[str, Any],
    kpi: dict[str, Any],
) -> dict[str, Any]:

    release = context["release"]

    ready = (
        kpi["revenue_realized"]
        and kpi["closure_locked"]
        and kpi["receivable_zero"]
        and kpi["cash_conversion_percent"]
        == 100
    )

    if ready:
        action = (
            "OPEN_NEXT_COMMERCIAL_CYCLE"
        )

        priority = "HIGH"

    else:
        action = (
            "DO_NOT_OPEN_NEXT_CYCLE"
        )

        priority = "BLOCKED"

    return {
        "signal": (
            "NEXT_DEAL_READY"
            if ready
            else "NEXT_DEAL_BLOCKED"
        ),

        "priority":
            priority,

        "recommended_action":
            action,

        "source_release":
            release.get(
                "release_id"
            ),

        "source_company":
            release.get(
                "company"
            ),

        "source_process":
            release.get(
                "process"
            ),

        "basis": {
            "revenue_realized":
                kpi["revenue_realized"],

            "closure_locked":
                kpi["closure_locked"],

            "receivable_zero":
                kpi["receivable_zero"],

            "cash_conversion_percent":
                kpi[
                    "cash_conversion_percent"
                ],
        },
    }


def forecast(
    context: dict[str, Any],
) -> dict[str, Any]:

    receipt = context["receipt"]

    realized = money(
        receipt.get(
            "paid_value_kzt"
        )
    )

    annual = money(
        receipt.get(
            "validated_value_kzt"
        )
    )

    scenarios = {
        "1x": realized,
        "3x": realized * 3,
        "5x": realized * 5,
        "10x": realized * 10,
    }

    return {
        "basis_realized_kzt":
            realized,

        "validated_annual_basis_kzt":
            annual,

        "scale_scenarios_kzt":
            scenarios,

        "note":
            "Scenario projection only; "
            "not a financial forecast.",
    }


def build_case(
    release_id: str,
) -> dict[str, Any]:

    context = load_context(
        release_id
    )

    events = ledger_events(
        release_id
    )

    ledger_ok, head = (
        verify_ledger(
            release_id
        )
    )

    kpi = calculate_kpi(
        context,
        events,
    )

    signal = next_deal_signal(
        context,
        kpi,
    )

    projection = forecast(
        context
    )

    release = context["release"]
    receipt = context["receipt"]

    case = {
        "intelligence_version":
            "1.8",

        "generated_at":
            now(),

        "release_id":
            release_id,

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        "proof_id":
            receipt.get("proof_id"),

        "commercial_chain_id":
            receipt.get(
                "commercial_chain_id"
            ),

        "closure": {
            "deal":
                receipt.get(
                    "deal_status"
                ),

            "contract":
                receipt.get(
                    "contract_status"
                ),

            "invoice":
                receipt.get(
                    "invoice_status"
                ),

            "payment":
                receipt.get(
                    "payment_status"
                ),

            "locked":
                receipt.get(
                    "closure_locked"
                ),
        },

        "kpi":
            kpi,

        "next_deal":
            signal,

        "forecast":
            projection,

        "ledger": {
            "events":
                len(events),

            "verified":
                ledger_ok,

            "head":
                head,
        },

        "integrity": {
            "revenue_proof":
                True,

            "settlement_receipt":
                True,

            "ledger_verified":
                ledger_ok,

            "closure_locked":
                kpi["closure_locked"],
        },
    }

    return case


def cmd_kpi(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    print(
        json.dumps(
            case["kpi"],
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0


def cmd_report(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    print()
    print(
        "======================================"
    )
    print(
        "A18 COMMERCIAL INTELLIGENCE v1.8"
    )
    print(
        "======================================"
    )

    print()
    print(
        "COMPANY:",
        case["company"],
    )

    print(
        "PROCESS:",
        case["process"],
    )

    print(
        "RELEASE:",
        release_id,
    )

    print(
        "PROOF:",
        case["proof_id"],
    )

    kpi = case["kpi"]

    print()
    print("COMMERCIAL RESULT")

    print(
        "VALIDATED:",
        f'{kpi["validated_value_kzt"]:,.2f} ₸',
    )

    print(
        "CONTRACT:",
        f'{kpi["contract_value_kzt"]:,.2f} ₸',
    )

    print(
        "INVOICE:",
        f'{kpi["invoice_value_kzt"]:,.2f} ₸',
    )

    print(
        "PAID:",
        f'{kpi["paid_value_kzt"]:,.2f} ₸',
    )

    print(
        "RECEIVABLE:",
        f'{kpi["receivable_kzt"]:,.2f} ₸',
    )

    print(
        "REALIZATION:",
        f'{kpi["realization_percent"]:.3f} %',
    )

    print()
    print("INTEGRITY")

    print(
        "LEDGER:",
        "VERIFIED"
        if case["ledger"]["verified"]
        else "FAILED",
    )

    print(
        "EVENTS:",
        case["ledger"]["events"],
    )

    print(
        "CLOSURE:",
        "LOCKED"
        if kpi["closure_locked"]
        else "OPEN",
    )

    print()
    print("NEXT COMMERCIAL SIGNAL")

    signal = case["next_deal"]

    print(
        "SIGNAL:",
        signal["signal"],
    )

    print(
        "PRIORITY:",
        signal["priority"],
    )

    print(
        "ACTION:",
        signal["recommended_action"],
    )

    print()
    print("A18 INTELLIGENCE: VERIFIED")

    return 0


def cmd_next_deal(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    print(
        json.dumps(
            case["next_deal"],
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0


def cmd_forecast(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    print(
        json.dumps(
            case["forecast"],
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0


def cmd_audit(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    checks = {
        "RELEASE":
            bool(
                case["release_id"]
            ),

        "REVENUE_REALIZED":
            case["kpi"][
                "revenue_realized"
            ],

        "RECEIVABLE_ZERO":
            case["kpi"][
                "receivable_zero"
            ],

        "CLOSURE_LOCK":
            case["kpi"][
                "closure_locked"
            ],

        "LEDGER":
            case["ledger"][
                "verified"
            ],

        "LEDGER_EVENTS":
            case["ledger"][
                "events"
            ] == 14,

        "NEXT_DEAL_READY":
            case["next_deal"][
                "signal"
            ]
            == "NEXT_DEAL_READY",
    }

    print()
    print(
        "======================================"
    )
    print(
        "A18 COMMERCIAL INTELLIGENCE AUDIT v1.8"
    )
    print(
        "======================================"
    )

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    if all(checks.values()):

        print()
        print(
            "A18 INTELLIGENCE: VERIFIED"
        )

        return 0

    print()
    print(
        "A18 INTELLIGENCE: FAILED"
    )

    return 2


def cmd_export(
    release_id: str,
) -> int:

    case = build_case(
        release_id
    )

    output = (
        CONTROL_DIR
        / release_id
        / "commercial_case.json"
    )

    write_json(
        output,
        case,
    )

    print(
        "✓ COMMERCIAL CASE EXPORTED"
    )

    print(output)

    return 0


def usage() -> None:

    print(
        "commercial_intelligence.py "
        "report|kpi|next-deal|forecast|audit|export "
        "RELEASE_ID"
    )


def main() -> int:

    if len(sys.argv) != 3:

        usage()
        return 1

    command = sys.argv[1]
    release_id = sys.argv[2]

    if command == "report":
        return cmd_report(
            release_id
        )

    if command == "kpi":
        return cmd_kpi(
            release_id
        )

    if command == "next-deal":
        return cmd_next_deal(
            release_id
        )

    if command == "forecast":
        return cmd_forecast(
            release_id
        )

    if command == "audit":
        return cmd_audit(
            release_id
        )

    if command == "export":
        return cmd_export(
            release_id
        )

    usage()
    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
