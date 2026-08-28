#!/usr/bin/env python3

"""
A18 OS — Commercial Gate v1.0

Единая проверка готовности доказанного результата
к коммерческому использованию.

Контур:

Process Audit
    ↓
Completed Pilots
    ↓
Evidence
    ↓
Repeatability
    ↓
Canonical Case
    ↓
ROI
    ↓
Commercial Gate
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "market_validation"

AUDITS_FILE = DATA_DIR / "process_audits.json"
PILOTS_FILE = DATA_DIR / "pilots.json"
CASES_FILE = DATA_DIR / "case_studies.json"
ROI_FILE = DATA_DIR / "roi_models.json"


def load_json(path):
    if not path.exists():
        return []

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def get_audit(audit_id):
    audits = load_json(AUDITS_FILE)

    return next(
        (
            a for a in audits
            if a.get("id") == audit_id
        ),
        None
    )


def get_pilots(audit_id):
    pilots = load_json(PILOTS_FILE)

    return [
        p for p in pilots
        if p.get("audit_id") == audit_id
        and p.get("status") == "done"
        and p.get("baseline_minutes") is not None
        and p.get("after_minutes") is not None
    ]


def get_canonical_case(audit_id):
    cases = load_json(CASES_FILE)

    candidates = [
        c for c in cases
        if c.get("audit_id") == audit_id
        and c.get("status") == "validated"
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda c: (
            bool(c.get("canonical")),
            bool(c.get("repeatability")),
            c.get("measurements", 0),
            c.get("id", 0)
        )
    )


def get_roi(case_id):
    rois = load_json(ROI_FILE)

    candidates = [
        r for r in rois
        if r.get("case_id") == case_id
        and r.get("status") == "calculated"
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda r: r.get("id", 0)
    )


def check(audit_id):

    audit = get_audit(audit_id)
    pilots = get_pilots(audit_id)
    case = get_canonical_case(audit_id)

    roi = None

    if case:
        roi = get_roi(case.get("id"))

    checks = {
        "audit": audit is not None,

        "pilots": len(pilots) >= 2,

        "evidence": (
            len(pilots) >= 2
            and all(
                p.get("baseline_minutes") is not None
                and p.get("after_minutes") is not None
                for p in pilots
            )
        ),

        "repeatability": (
            case is not None
            and bool(case.get("repeatability"))
            and int(case.get("measurements", 0)) >= 2
        ),

        "canonical_case": (
            case is not None
            and bool(case.get("canonical"))
            and case.get("status") == "validated"
        ),

        "roi": (
            roi is not None
            and roi.get("status") == "calculated"
        ),

        "roi_values": (
            roi is not None
            and roi.get("monthly_value") is not None
            and roi.get("annual_value") is not None
        )
    }

    commercial_ready = all(checks.values())

    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║ A18 COMMERCIAL GATE                             ║")
    print("╠══════════════════════════════════════════════════╣")

    if audit:
        print(
            f"║ Компания:    {audit.get('company', '-'):<34}║"
        )
        print(
            f"║ Процесс:     {audit.get('process_name', '-'):<34}║"
        )
    else:
        print("║ Компания:    —                                  ║")
        print("║ Процесс:     —                                  ║")

    print("╠══════════════════════════════════════════════════╣")

    print(
        f"║ AUDIT             {'✓ PASS' if checks['audit'] else '✗ FAIL':<27}║"
    )

    print(
        f"║ PILOTS            {len(pilots):<27}║"
    )

    print(
        f"║ EVIDENCE          {'✓ PASS' if checks['evidence'] else '✗ FAIL':<27}║"
    )

    print(
        f"║ REPEATABILITY     {'✓ CONFIRMED' if checks['repeatability'] else '✗ FAIL':<27}║"
    )

    if case:
        case_label = f"✓ #{case.get('id')}"
    else:
        case_label = "✗ NONE"

    print(
        f"║ CANONICAL CASE    {case_label:<27}║"
    )

    print(
        f"║ ROI               {'✓ CALCULATED' if checks['roi'] else '✗ FAIL':<27}║"
    )

    print(
        f"║ ROI VALUES        {'✓ PRESENT' if checks['roi_values'] else '✗ FAIL':<27}║"
    )

    print("╠══════════════════════════════════════════════════╣")

    if case:
        print(
            f"║ BEFORE            {float(case.get('before_minutes', 0)):.1f} мин{'':<20}║"
        )
        print(
            f"║ AFTER             {float(case.get('after_minutes', 0)):.1f} мин{'':<20}║"
        )
        print(
            f"║ IMPROVEMENT       {float(case.get('improvement_percent', 0)):.2f}%{'':<19}║"
        )

    if roi:
        print(
            f"║ MONTHLY           {float(roi.get('monthly_value', 0)):,.0f} ₸{'':<16}║"
        )
        print(
            f"║ ANNUAL            {float(roi.get('annual_value', 0)):,.0f} ₸{'':<16}║"
        )

    print("╠══════════════════════════════════════════════════╣")

    if commercial_ready:
        print("║ COMMERCIAL GATE  ✓ PASS                         ║")
    else:
        print("║ COMMERCIAL GATE  ✗ FAIL                         ║")

    print("╚══════════════════════════════════════════════════╝")
    print()

    print("=== COMMERCIAL CHECKS ===")

    for name, result in checks.items():
        print(
            f"{'✓' if result else '✗'} {name.upper()}"
        )

    print()

    return 0 if commercial_ready else 2


def main():

    if len(sys.argv) < 2:
        print(
            """
A18 OS — Commercial Gate v1.0

Команда:

  check <audit_id>

Пример:

  python3 modules/a18_market_validation/commercial_check.py check 2
"""
        )
        return 0

    command = sys.argv[1]

    if command == "check":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id")
            return 1

        return check(
            int(sys.argv[2])
        )

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
