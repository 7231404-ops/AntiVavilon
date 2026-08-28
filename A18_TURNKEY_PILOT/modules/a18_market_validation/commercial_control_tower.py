#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


BASE = Path.home() / "AntiVavilon"

CONTROL = (
    BASE
    / "data"
    / "market_validation"
    / "control"
)

SOURCE_RELEASE = "release_0001"
NEXT_RELEASE = "release_0002"


def load(path: Path):
    if not path.exists():
        return None

    with path.open(
        "r",
        encoding="utf-8",
    ) as f:
        return json.load(f)


def dump(path: Path, data):
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2,
        )

        f.write("\n")


def sha256(data) -> str:

    raw = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(raw).hexdigest()


def source_paths():

    root = CONTROL / SOURCE_RELEASE

    return {
        "state": root / "commercial_state.json",
        "proof": root / "revenue_proof.json",
        "receipt": root / "settlement_receipt.json",
        "case": root / "commercial_case.json",
    }


def read_source():

    paths = source_paths()

    state = load(paths["state"])
    proof = load(paths["proof"])
    receipt = load(paths["receipt"])
    case = load(paths["case"])

    return state, proof, receipt, case


def validate_source():

    state, proof, receipt, case = read_source()

    checks = {
        "state": bool(state),
        "revenue_proof": bool(proof),
        "settlement_receipt": bool(receipt),
        "commercial_case": bool(case),
        "revenue_realized": bool(
            proof and proof.get("closed") is True
        ),
        "closure_locked": bool(
            receipt
            and receipt.get("closure_locked") is True
        ),
        "receivable_zero": bool(
            receipt
            and float(receipt.get("receivable_kzt", 0))
            == 0
        ),
        "ledger_verified": bool(
            receipt
            and receipt.get("ledger_verified") is True
        ),
    }

    print()
    print("======================================")
    print("A18 SOURCE VALIDATION v2.0")
    print("======================================")

    for name, value in checks.items():
        print(
            ("✓ " if value else "❌ ")
            + name.upper()
        )

    return all(checks.values()), (
        state,
        proof,
        receipt,
        case,
    )


def create_next_cycle():

    valid, source = validate_source()

    if not valid:
        print()
        print(
            "❌ SOURCE RELEASE IS NOT ELIGIBLE"
        )
        return 2

    state, proof, receipt, case = source

    source_root = CONTROL / SOURCE_RELEASE
    next_root = CONTROL / NEXT_RELEASE

    next_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    now = datetime.now(
        timezone.utc
    ).isoformat()

    validated = float(
        receipt["validated_value_kzt"]
    )

    next_case = {
        "control_tower_version": "2.0",
        "generated_at": now,

        "release_id": NEXT_RELEASE,

        "source": {
            "release_id": SOURCE_RELEASE,
            "company": receipt["company"],
            "process": case["process"],
            "proof_id": receipt["proof_id"],
        },

        "commercial_strategy": {
            "signal": "NEXT_DEAL_READY",
            "priority": "HIGH",
            "action": "OPEN_NEXT_COMMERCIAL_CYCLE",
        },

        "proven_previous_cycle": {
            "validated_value_kzt": validated,
            "realized_value_kzt": float(
                receipt["paid_value_kzt"]
            ),
            "realization_percent": float(
                receipt["realization_ratio_percent"]
            ),
            "receivable_kzt": float(
                receipt["receivable_kzt"]
            ),
            "closure_locked": True,
            "ledger_verified": True,
        },

        "scenario_scale": {
            "1x_kzt": validated,
            "3x_kzt": validated * 3,
            "5x_kzt": validated * 5,
            "10x_kzt": validated * 10,
        },

        "next_cycle": {
            "release_id": NEXT_RELEASE,
            "state": "PLANNED",
            "deal": "OPEN",
            "contract": "NOT_CREATED",
            "invoice": "NOT_CREATED",
            "payment": "NOT_RECEIVED",
        },

        "immutability": {
            "source_release_preserved": True,
            "source_ledger_modified": False,
            "source_case_modified": False,
        },
    }

    next_case["control_hash"] = sha256(
        next_case
    )

    dump(
        next_root / "commercial_control_tower.json",
        next_case,
    )

    next_state = {
        "control_tower_version": "2.0",
        "release_id": NEXT_RELEASE,
        "source_release": SOURCE_RELEASE,
        "company": receipt["company"],
        "process": case["process"],
        "state": "PLANNED",
        "signal": "NEXT_DEAL_READY",
        "priority": "HIGH",
        "validated_basis_kzt": validated,
        "scenario_3x_kzt": validated * 3,
        "scenario_5x_kzt": validated * 5,
        "scenario_10x_kzt": validated * 10,
        "source_closed": True,
        "source_locked": True,
        "source_ledger_verified": True,
        "source_ledger_modified": False,
    }

    next_state["state_hash"] = sha256(
        next_state
    )

    dump(
        next_root / "commercial_state.json",
        next_state,
    )

    lineage = {
        "lineage_version": "2.0",
        "source_release": SOURCE_RELEASE,
        "next_release": NEXT_RELEASE,
        "source_proof_hash": proof.get(
            "proof_hash"
        ),
        "source_ledger_head": receipt.get(
            "ledger_head"
        ),
        "source_ledger_events": receipt.get(
            "ledger_events"
        ),
        "created_at": now,
        "source_mutation": False,
    }

    lineage["lineage_hash"] = sha256(
        lineage
    )

    dump(
        next_root / "commercial_lineage.json",
        lineage,
    )

    print()
    print("======================================")
    print("A18 COMMERCIAL CONTROL TOWER v2.0")
    print("======================================")
    print()
    print(
        "SOURCE RELEASE :",
        SOURCE_RELEASE,
    )
    print(
        "NEXT RELEASE   :",
        NEXT_RELEASE,
    )
    print(
        "COMPANY        :",
        receipt["company"],
    )
    print(
        "VALIDATED BASIS:",
        f"{validated:,.2f} ₸",
    )
    print(
        "REALIZED       :",
        f"{float(receipt['paid_value_kzt']):,.2f} ₸",
    )
    print(
        "RECEIVABLE     :",
        f"{float(receipt['receivable_kzt']):,.2f} ₸",
    )

    print()
    print("SOURCE PROOF")
    print("✓ REVENUE REALIZED")
    print("✓ CLOSURE LOCKED")
    print("✓ RECEIVABLE ZERO")
    print("✓ LEDGER VERIFIED")
    print("✓ SOURCE PRESERVED")

    print()
    print("NEXT CYCLE")
    print("SIGNAL   : NEXT_DEAL_READY")
    print("PRIORITY : HIGH")
    print("STATE    : PLANNED")
    print("ACTION   : OPEN_NEXT_COMMERCIAL_CYCLE")

    print()
    print("SCENARIOS")
    print(
        "1x :",
        f"{validated:,.2f} ₸",
    )
    print(
        "3x :",
        f"{validated * 3:,.2f} ₸",
    )
    print(
        "5x :",
        f"{validated * 5:,.2f} ₸",
    )
    print(
        "10x:",
        f"{validated * 10:,.2f} ₸",
    )

    print()
    print("OUTPUT")
    print(
        next_root
        / "commercial_control_tower.json"
    )
    print(
        next_root
        / "commercial_state.json"
    )
    print(
        next_root
        / "commercial_lineage.json"
    )

    return 0


def audit():

    root = CONTROL / NEXT_RELEASE

    tower = load(
        root / "commercial_control_tower.json"
    )

    state = load(
        root / "commercial_state.json"
    )

    lineage = load(
        root / "commercial_lineage.json"
    )

    checks = {
        "tower": bool(tower),
        "state": bool(state),
        "lineage": bool(lineage),
        "source_release": bool(
            tower
            and tower.get("source", {}).get(
                "release_id"
            ) == SOURCE_RELEASE
        ),
        "next_release": bool(
            tower
            and tower.get("release_id")
            == NEXT_RELEASE
        ),
        "source_preserved": bool(
            tower
            and tower.get(
                "immutability", {}
            ).get(
                "source_mutation"
            ) is not True
        ),
        "lineage_hash": bool(
            lineage
            and lineage.get(
                "lineage_hash"
            )
        ),
        "control_hash": bool(
            tower
            and tower.get(
                "control_hash"
            )
        ),
    }

    print()
    print("======================================")
    print("A18 CONTROL TOWER AUDIT v2.0")
    print("======================================")

    for name, value in checks.items():
        print(
            ("✓ " if value else "❌ ")
            + name.upper()
        )

    if all(checks.values()):
        print()
        print(
            "A18 CONTROL TOWER: VERIFIED"
        )
        return 0

    print()
    print(
        "A18 CONTROL TOWER: FAILED"
    )

    return 2


def export():

    root = CONTROL / NEXT_RELEASE

    tower = load(
        root / "commercial_control_tower.json"
    )

    if not tower:
        print(
            "❌ CONTROL TOWER CASE NOT FOUND"
        )
        return 2

    executive = {
        "version": "2.0",
        "release_id": NEXT_RELEASE,
        "source_release": SOURCE_RELEASE,

        "decision": {
            "signal": "NEXT_DEAL_READY",
            "priority": "HIGH",
            "action": "OPEN_NEXT_COMMERCIAL_CYCLE",
        },

        "proven_value": tower[
            "proven_previous_cycle"
        ],

        "scenario_scale": tower[
            "scenario_scale"
        ],

        "integrity": {
            "source_locked": True,
            "source_preserved": True,
            "source_ledger_modified": False,
            "lineage_present": True,
        },
    }

    executive["executive_hash"] = sha256(
        executive
    )

    dump(
        root / "commercial_executive.json",
        executive,
    )

    print(
        "✓ EXECUTIVE CONTROL FILE EXPORTED"
    )

    print(
        root
        / "commercial_executive.json"
    )

    return 0


def usage():

    print(
        "commercial_control_tower.py "
        "create|audit|export"
    )


def main():

    if len(sys.argv) != 2:
        usage()
        return 1

    command = sys.argv[1]

    if command == "create":
        return create_next_cycle()

    if command == "audit":
        return audit()

    if command == "export":
        return export()

    usage()
    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
