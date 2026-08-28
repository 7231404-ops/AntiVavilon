#!/usr/bin/env python3
"""
A18 OS — Market Validation Control Layer v1.0

Единая управленческая точка входа над:

    Process Audit
        ↓
    Pilot
        ↓
    Evidence
        ↓
    Case Study
        ↓
    ROI

ВАЖНО:
Этот модуль ничего не пересчитывает и не изменяет.
Он только читает существующие JSON-данные
и собирает единый статус Market Validation.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "market_validation"

AUDITS_FILE = DATA_DIR / "process_audits.json"
PILOTS_FILE = DATA_DIR / "pilots.json"
CASES_FILE = DATA_DIR / "case_studies.json"
ROI_FILE = DATA_DIR / "roi_models.json"


def load_json(path: Path, default=None):
    if not path.exists():
        return default

    try:
        return json.loads(
            path.read_text(encoding="utf-8")
        )
    except Exception:
        return default


def find_by_id(items, item_id):
    for item in items or []:
        if item.get("id") == item_id:
            return item
    return None


def get_status(audit_id: int):

    audits = load_json(AUDITS_FILE, [])
    pilots = load_json(PILOTS_FILE, [])
    cases = load_json(CASES_FILE, [])
    rois = load_json(ROI_FILE, [])

    audit = find_by_id(audits, audit_id)

    if not audit:
        print(f"❌ Audit {audit_id} не найден")
        raise SystemExit(1)

    audit_pilots = [
        p for p in pilots
        if p.get("audit_id") == audit_id
    ]

    completed = [
        p for p in audit_pilots
        if p.get("status") == "done"
        and p.get("baseline_minutes") is not None
        and p.get("after_minutes") is not None
    ]

    case_list = [
        c for c in cases
        if c.get("audit_id") == audit_id
    ]

    validated_cases = [
        c for c in case_list
        if c.get("status") == "validated"
    ]

    case = None

    if validated_cases:
        # Canonical Case:
        # 1. repeatability=true
        # 2. максимальное число измерений
        # 3. самый новый ID
        case = max(
            validated_cases,
            key=lambda c: (
                bool(c.get("repeatability")),
                c.get("measurements", 0),
                c.get("id", 0)
            )
        )
    elif case_list:
        case = max(
            case_list,
            key=lambda c: c.get("id", 0)
        )

    roi_list = []

    if case:
        case_id = case.get("id")

        roi_list = [
            r for r in rois
            if r.get("case_id") == case_id
        ]

    roi = None

    if roi_list:
        roi = max(
            roi_list,
            key=lambda r: r.get("id", 0)
        )

    # -------------------------------------------------
    # Evidence
    # -------------------------------------------------

    before_values = [
        float(p["baseline_minutes"])
        for p in completed
    ]

    after_values = [
        float(p["after_minutes"])
        for p in completed
    ]

    improvement_values = [
        float(p.get("improvement_percent"))
        for p in completed
        if p.get("improvement_percent") is not None
    ]

    evidence_confirmed = len(completed) >= 2

    avg_before = (
        mean(before_values)
        if before_values
        else None
    )

    avg_after = (
        mean(after_values)
        if after_values
        else None
    )

    avg_improvement = (
        mean(improvement_values)
        if improvement_values
        else None
    )

    # -------------------------------------------------
    # Commercial readiness
    # -------------------------------------------------

    checks = {
        "audit": audit is not None,
        "pilots": len(completed) >= 1,
        "evidence": len(completed) >= 1,
        "repeatability": evidence_confirmed,
        "case": case is not None
        and case.get("status") == "validated",
        "roi": roi is not None
        and roi.get("status") == "calculated",
    }

    commercial_ready = all(checks.values())

    # -------------------------------------------------
    # Output
    # -------------------------------------------------

    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║ A18 MARKET VALIDATION                            ║")
    print("╠══════════════════════════════════════════════════╣")
    print(
        f"║ Компания:    {audit.get('company', '-'):<35}║"
    )
    print(
        f"║ Процесс:     {audit.get('process_name', audit.get('process', '-')):<35}║"
    )
    print("╠══════════════════════════════════════════════════╣")

    print(
        f"║ AUDIT        {'✓ PASS' if checks['audit'] else '✗ FAIL':<34}║"
    )

    print(
        f"║ PILOTS       {len(completed):<33}║"
    )

    print(
        f"║ EVIDENCE     {'✓ PASS' if checks['evidence'] else '✗ FAIL':<34}║"
    )

    print(
        f"║ REPEATABILITY{'✓ CONFIRMED' if checks['repeatability'] else '○ NOT YET':<33}║"
    )

    if case:
        case_status = case.get("status", "-").upper()
        print(
            f"║ CASE         {case_status:<34}║"
        )
    else:
        print(
            "║ CASE         —                                  ║"
        )

    if roi:
        roi_status = roi.get("status", "-").upper()
        print(
            f"║ ROI          {roi_status:<34}║"
        )
    else:
        print(
            "║ ROI          —                                  ║"
        )

    print("╠══════════════════════════════════════════════════╣")

    if avg_before is not None:
        print(
            f"║ BEFORE       {avg_before:,.1f} мин{'':<22}║"
        )
    else:
        print(
            "║ BEFORE       —                                  ║"
        )

    if avg_after is not None:
        print(
            f"║ AFTER        {avg_after:,.1f} мин{'':<22}║"
        )
    else:
        print(
            "║ AFTER        —                                  ║"
        )

    if avg_improvement is not None:
        print(
            f"║ IMPROVEMENT  {avg_improvement:.2f}%{'':<25}║"
        )
    else:
        print(
            "║ IMPROVEMENT  —                                  ║"
        )

    # ROI values — читаем несколько возможных названий
    if roi:

        monthly = (
            roi.get("monthly_value")
            or roi.get("monthly_savings")
            or roi.get("monthly_effect")
            or roi.get("effect_month")
            or roi.get("monthly")
        )

        annual = (
            roi.get("annual_value")
            or roi.get("annual_savings")
            or roi.get("annual_effect")
            or roi.get("effect_year")
            or roi.get("annual")
        )

        if monthly is not None:
            print(
                f"║ MONTHLY      {float(monthly):,.0f} ₸{'':<23}║"
            )
        else:
            print(
                "║ MONTHLY      —                                  ║"
            )

        if annual is not None:
            print(
                f"║ ANNUAL       {float(annual):,.0f} ₸{'':<23}║"
            )
        else:
            print(
                "║ ANNUAL       —                                  ║"
            )

    print("╠══════════════════════════════════════════════════╣")

    if commercial_ready:
        print(
            "║ COMMERCIAL STATUS: READY                        ║"
        )
    else:
        print(
            "║ COMMERCIAL STATUS: NOT READY                    ║"
        )

    print("╚══════════════════════════════════════════════════╝")
    print()

    # Машинный статус
    print("=== VALIDATION CHECKS ===")

    for name, result in checks.items():
        print(
            f"{'✓' if result else '✗'} {name.upper()}"
        )

    print()

    return 0 if commercial_ready else 2


def list_audits():

    audits = load_json(AUDITS_FILE, [])
    pilots = load_json(PILOTS_FILE, [])
    cases = load_json(CASES_FILE, [])
    rois = load_json(ROI_FILE, [])

    print()
    print("=== A18 MARKET VALIDATION REGISTRY ===")
    print()

    if not audits:
        print("Аудитов нет.")
        return 0

    for audit in audits:

        audit_id = audit.get("id")

        company = audit.get("company", "-")
        process = audit.get(
            "process_name",
            audit.get("process", "-")
        )

        completed = [
            p for p in pilots
            if p.get("audit_id") == audit_id
            and p.get("status") == "done"
        ]

        # Один Audit должен иметь только один
        # коммерчески активный Canonical Case.
        candidate_cases = [
            c for c in cases
            if c.get("audit_id") == audit_id
            and c.get("status") == "validated"
        ]

        canonical_case = None

        if candidate_cases:
            canonical_case = max(
                candidate_cases,
                key=lambda c: (
                    bool(c.get("repeatability")),
                    c.get("measurements", 0),
                    c.get("id", 0)
                )
            )

        audit_cases = (
            [canonical_case]
            if canonical_case
            else []
        )

        roi_count = 0

        if canonical_case:
            roi_count = sum(
                1
                for r in rois
                if r.get("case_id") == canonical_case.get("id")
                and r.get("status") == "calculated"
            )

        print(
            f"[{audit_id}] "
            f"{company} | "
            f"{process} | "
            f"pilots={len(completed)} | "
            f"validated={len(audit_cases)} | "
            f"roi={roi_count}"
        )

    print()

    return 0


def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Market Validation Control Layer v1.0

Команды:

  status <audit_id>
      единый статус Market Validation

  list
      список всех Market Validation

Примеры:

  python3 modules/a18_market_validation/market_validation.py status 2

  python3 modules/a18_market_validation/market_validation.py list
"""
        )

        return 0

    command = sys.argv[1]

    if command == "status":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id")
            return 1

        return get_status(
            int(sys.argv[2])
        )

    if command == "list":
        return list_audits()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
