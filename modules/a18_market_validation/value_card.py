#!/usr/bin/env python3

"""
A18 OS — Commercial Value Card v1.0

Формирует коммерческую карточку только
из подтверждённого Canonical Case + ROI.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "market_validation"

CASES_FILE = DATA_DIR / "case_studies.json"
ROI_FILE = DATA_DIR / "roi_models.json"


def load_json(path):
    if not path.exists():
        return []

    return json.loads(
        path.read_text(encoding="utf-8")
    )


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


def build(audit_id):

    case = get_canonical_case(audit_id)

    if not case:
        print("❌ Canonical Case не найден.")
        return 1

    roi = get_roi(case.get("id"))

    if not roi:
        print("❌ ROI для Canonical Case не найден.")
        return 1

    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║ A18 COMMERCIAL VALUE CARD                       ║")
    print("╠══════════════════════════════════════════════════╣")

    print(
        f"║ Компания:    {case.get('company', '-'):<34}║"
    )

    print(
        f"║ Процесс:     {case.get('process', '-'):<34}║"
    )

    print("╠══════════════════════════════════════════════════╣")

    print(
        f"║ BEFORE       {float(case.get('before_minutes', 0)):.1f} мин{'':<25}║"
    )

    print(
        f"║ AFTER        {float(case.get('after_minutes', 0)):.1f} мин{'':<25}║"
    )

    print(
        f"║ IMPROVEMENT  {float(case.get('improvement_percent', 0)):.2f}%{'':<23}║"
    )

    print(
        f"║ MEASUREMENTS {case.get('measurements', 0):<32}║"
    )

    print(
        f"║ REPEATABILITY {'CONFIRMED' if case.get('repeatability') else 'NO':<30}║"
    )

    print("╠══════════════════════════════════════════════════╣")

    print(
        f"║ MONTHLY      {float(roi.get('monthly_value', 0)):,.0f} ₸{'':<20}║"
    )

    print(
        f"║ ANNUAL       {float(roi.get('annual_value', 0)):,.0f} ₸{'':<20}║"
    )

    print("╠══════════════════════════════════════════════════╣")

    print("║ VALIDATION    CONFIRMED                         ║")
    print("║ CASE          VALIDATED                         ║")
    print("║ ROI           CALCULATED                        ║")
    print("║ COMMERCIAL    READY                             ║")

    print("╚══════════════════════════════════════════════════╝")
    print()

    print("=== COMMERCIAL CLAIM ===")
    print()

    print(
        f"{case.get('company')} — {case.get('process')}:"
    )

    print(
        f"время процесса сокращено "
        f"с {float(case.get('before_minutes', 0)):.1f} "
        f"до {float(case.get('after_minutes', 0)):.1f} минут "
        f"({float(case.get('improvement_percent', 0)):.2f}%)."
    )

    print(
        f"Эффект рассчитан на основании "
        f"{case.get('measurements', 0)} измерений."
    )

    print(
        f"Расчётный экономический эффект: "
        f"{float(roi.get('monthly_value', 0)):,.0f} ₸/месяц "
        f"или {float(roi.get('annual_value', 0)):,.0f} ₸/год."
    )

    print()

    return 0


def main():

    if len(sys.argv) < 2:
        print(
            """
A18 OS — Commercial Value Card v1.0

Команда:

  value <audit_id>

Пример:

  python3 modules/a18_market_validation/value_card.py value 2
"""
        )
        return 0

    command = sys.argv[1]

    if command == "value":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id")
            return 1

        return build(
            int(sys.argv[2])
        )

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
