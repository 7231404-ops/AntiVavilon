#!/usr/bin/env python3
"""
A18 OS — Case Study Generator v1.0

Создаёт коммерческую карточку результата
на основе Process Audit + Pilot Evidence.

Команды:

    generate <audit_id>
        создать Case Study

    report <case_id>
        показать кейс

    list
        список кейсов

    sync
        проверка целостности
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "market_validation"

AUDITS_FILE = DATA_DIR / "process_audits.json"
PILOTS_FILE = DATA_DIR / "pilots.json"
CASES_FILE = DATA_DIR / "case_studies.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_json(path: Path, default=None):
    if not path.exists():
        return default

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def save_json(path: Path, data):
    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )


def calculate_evidence(audit_id: int):

    audits = load_json(AUDITS_FILE, [])
    pilots = load_json(PILOTS_FILE, [])

    audit = next(
        (
            a for a in audits
            if a.get("id") == audit_id
        ),
        None
    )

    if not audit:
        return None


    results = []

    for pilot in pilots:

        if pilot.get("audit_id") != audit_id:
            continue

        if pilot.get("status") != "done":
            continue

        before = pilot.get(
            "baseline_minutes"
        )

        after = pilot.get(
            "after_minutes"
        )

        if before is None or after is None:
            continue

        results.append(
            {
                "pilot_id": pilot["id"],
                "before": before,
                "after": after,
                "improvement": pilot.get(
                    "improvement_percent"
                )
            }
        )


    if not results:
        return None


    return {
        "audit_id": audit_id,
        "company": audit.get("company"),
        "process": audit.get(
            "process_name"
        ),
        "measurements": len(results),
        "before_avg": mean(
            r["before"]
            for r in results
        ),
        "after_avg": mean(
            r["after"]
            for r in results
        ),
        "improvement_avg": mean(
            r["improvement"]
            for r in results
        ),
        "repeatability": len(results) >= 2,
        "pilots": results
    }



def generate(audit_id:int):

    cases = load_json(
        CASES_FILE,
        []
    )

    evidence = calculate_evidence(
        audit_id
    )

    if not evidence:
        print(
            "❌ Нет доказательных данных."
        )
        raise SystemExit(1)


    case_id = max(
        [
            c.get("id",0)
            for c in cases
        ],
        default=0
    ) + 1


    case = {

        "id": case_id,

        "audit_id": audit_id,

        "company":
            evidence["company"],

        "process":
            evidence["process"],

        "problem":
            "Ручной сбор данных и задержка управленческого решения",

        "before_minutes":
            evidence["before_avg"],

        "after_minutes":
            evidence["after_avg"],

        "improvement_percent":
            evidence["improvement_avg"],

        "measurements":
            evidence["measurements"],

        "repeatability":
            evidence["repeatability"],

        "status":
            "validated",

        "created_at":
            now_iso()
    }


    cases.append(case)

    save_json(
        CASES_FILE,
        cases
    )


    print()
    print(
        "✅ CASE STUDY CREATED"
    )
    print()
    print(
        f"Case ID:       {case_id}"
    )
    print(
        f"Компания:      {case['company']}"
    )
    print(
        f"Процесс:       {case['process']}"
    )
    print(
        f"Улучшение:     {case['improvement_percent']:.2f}%"
    )
    print(
        "Status:        validated"
    )



def report(case_id:int):

    cases = load_json(
        CASES_FILE,
        []
    )

    case = next(
        (
            c for c in cases
            if c.get("id")==case_id
        ),
        None
    )


    if not case:
        print(
            "❌ Case не найден"
        )
        raise SystemExit(1)


    print()
    print(
        "=== A18 CASE STUDY ==="
    )
    print()

    print(
        f"Case ID:       {case['id']}"
    )
    print(
        f"Компания:      {case['company']}"
    )
    print(
        f"Процесс:       {case['process']}"
    )

    print()

    print(
        "Проблема:"
    )
    print(
        case["problem"]
    )

    print()

    print(
        f"До:            {case['before_minutes']:.1f} мин"
    )

    print(
        f"После:         {case['after_minutes']:.1f} мин"
    )

    print(
        f"Эффект:        {case['improvement_percent']:.2f}%"
    )

    print()

    print(
        f"Измерений:     {case['measurements']}"
    )

    print(
        f"Повторяемость: "
        f"{'CONFIRMED' if case['repeatability'] else 'NO'}"
    )

    print()

    print(
        "STATUS: VALIDATED"
    )



def list_cases():
    cases = load_json(
        CASES_FILE,
        []
    )

    print()
    print("=== A18 CASE STUDIES ===")
    print()

    active = [
        c for c in cases
        if c.get("status") == "validated"
        and c.get("status") != "superseded"
    ]

    if not active:
        print("Активных Case Studies нет.")
        return 0

    for c in active:
        canonical = (
            " | CANONICAL"
            if c.get("canonical")
            else ""
        )

        print(
            f"[{c.get('id')}] "
            f"{c.get('company', '-')} | "
            f"{c.get('process', '-')} | "
            f"{float(c.get('improvement_percent', 0)):.2f}%"
            f"{canonical}"
        )

    print()
    print("=== SUPERSEDED CASES ===")
    print()

    superseded = [
        c for c in cases
        if c.get("status") == "superseded"
    ]

    if not superseded:
        print("Нет.")
    else:
        for c in superseded:
            print(
                f"[{c.get('id')}] "
                f"{c.get('company', '-')} | "
                f"{c.get('process', '-')} | "
                f"{float(c.get('improvement_percent', 0)):.2f}%"
                f" | superseded"
                f" -> #{c.get('superseded_by', '-')}"
            )

    print()

    return 0


def sync():

    cases = load_json(
        CASES_FILE,
        []
    )

    errors=[]

    for c in cases:

        if not c.get("audit_id"):
            errors.append(
                f"Case {c.get('id')}: no audit"
            )


    print()
    print(
        "=== A18 CASE SYNC ==="
    )
    print()

    print(
        f"Cases: {len(cases)}"
    )


    if errors:

        for e in errors:
            print(e)

        print(
            "SYNC: FAILED"
        )

        raise SystemExit(1)


    print(
        "✅ Structure OK"
    )
    print(
        "SYNC: PASS"
    )



def main():

    if len(sys.argv)<2:
        return

    cmd=sys.argv[1]


    if cmd=="generate":

        generate(
            int(sys.argv[2])
        )

    elif cmd=="report":

        report(
            int(sys.argv[2])
        )

    elif cmd=="list":

        list_cases()

    elif cmd=="sync":

        sync()


if __name__=="__main__":
    main()
