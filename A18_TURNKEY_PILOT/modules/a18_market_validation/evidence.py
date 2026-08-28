#!/usr/bin/env python3
"""
A18 OS — Pilot Evidence Engine v1.0

Назначение:
Собирает завершённые Pilot по Process Audit
и формирует измеримую Evidence-карточку.

Команды:

    report <audit_id>
        показать Evidence по Process Audit

    list
        список доступных Process Audit

    sync
        проверить целостность Evidence-источников

Принцип:
    Process Audit
        ↓
    Pilot #1 / #2 / ...
        ↓
    BEFORE / AFTER
        ↓
    Improvement
        ↓
    Evidence
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean
from typing import Any


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "market_validation"

AUDITS_FILE = DATA_DIR / "process_audits.json"
PILOTS_FILE = DATA_DIR / "pilots.json"


# ============================================================
# HELPERS
# ============================================================

def load_json(path: Path) -> Any:
    """Load JSON safely."""
    if not path.exists():
        print(f"ERROR: файл не найден: {path}")
        raise SystemExit(1)

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: повреждён JSON {path}: {exc}")
        raise SystemExit(1)


def load_audits() -> list[dict[str, Any]]:
    data = load_json(AUDITS_FILE)

    if not isinstance(data, list):
        print("ERROR: process_audits.json должен содержать массив.")
        raise SystemExit(1)

    return data


def load_pilots() -> list[dict[str, Any]]:
    data = load_json(PILOTS_FILE)

    if not isinstance(data, list):
        print("ERROR: pilots.json должен содержать массив.")
        raise SystemExit(1)

    return data


def find_audit(
    audits: list[dict[str, Any]],
    audit_id: int,
) -> dict[str, Any] | None:
    for audit in audits:
        if audit.get("id") == audit_id:
            return audit

    return None


def pilot_audit_id(pilot: dict[str, Any]) -> int | None:
    value = pilot.get("audit_id")

    if isinstance(value, int):
        return value

    if isinstance(value, str) and value.isdigit():
        return int(value)

    return None


# ============================================================
# MEASUREMENTS
# ============================================================


def get_measurements(
    pilot: dict[str, Any],
) -> tuple[float | None, float | None]:
    """
    Extract BEFORE / AFTER minutes.

    Supported Pilot Registry v1.x:

        baseline_minutes
        after_minutes

    Legacy support:

        measurements:
            {"before": 180, "after": 30}

        or:

        [
          {"phase":"before","minutes":180},
          {"phase":"after","minutes":30}
        ]
    """

    before = pilot.get("baseline_minutes")
    after = pilot.get("after_minutes")

    if before is None or after is None:

        measurements = pilot.get("measurements")

        if isinstance(measurements, dict):
            before = measurements.get("before")
            after = measurements.get("after")

        elif isinstance(measurements, list):

            for item in measurements:

                if not isinstance(item, dict):
                    continue

                phase = item.get("phase")
                minutes = item.get("minutes")

                if phase == "before":
                    before = minutes

                elif phase == "after":
                    after = minutes


    def to_number(value: Any) -> float | None:

        if isinstance(value, (int, float)):
            return float(value)

        if isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return None

        return None


    return (
        to_number(before),
        to_number(after),
    )


# ============================================================
# IMPROVEMENT
# ============================================================

def calculate_improvement(
    before: float,
    after: float,
) -> float:
    if before <= 0:
        return 0.0

    return ((before - after) / before) * 100.0


# ============================================================
# EVIDENCE
# ============================================================

def build_evidence(
    audit_id: int,
) -> dict[str, Any]:

    audits = load_audits()
    pilots = load_pilots()

    audit = find_audit(audits, audit_id)

    if audit is None:
        print(f"❌ Process Audit #{audit_id} не найден.")
        raise SystemExit(1)

    completed = []

    for pilot in pilots:
        if pilot_audit_id(pilot) != audit_id:
            continue

        status = pilot.get("status")

        if status != "done":
            continue

        before, after = get_measurements(pilot)

        if before is None or after is None:
            continue

        improvement = calculate_improvement(before, after)

        completed.append(
            {
                "pilot_id": pilot.get("id"),
                "before": before,
                "after": after,
                "improvement": improvement,
            }
        )

    if not completed:
        print(
            f"❌ Для Audit #{audit_id} "
            "нет завершённых измеренных пилотов."
        )
        raise SystemExit(1)

    improvements = [
        item["improvement"]
        for item in completed
    ]

    befores = [
        item["before"]
        for item in completed
    ]

    afters = [
        item["after"]
        for item in completed
    ]

    evidence = {
        "audit_id": audit_id,
        "company": audit.get("company"),
        "process_name": audit.get("process_name"),
        "pilot_count": len(completed),
        "pilots": completed,
        "average_before": mean(befores),
        "average_after": mean(afters),
        "average_improvement": mean(improvements),
        "min_improvement": min(improvements),
        "max_improvement": max(improvements),
        "repeatability": len(completed) >= 2,
    }

    return evidence


# ============================================================
# REPORT
# ============================================================

def report(audit_id: int) -> None:

    evidence = build_evidence(audit_id)

    print()
    print("=== A18 PILOT EVIDENCE ===")
    print()

    print(f"Audit ID:             {evidence['audit_id']}")
    print(f"Компания:             {evidence['company']}")
    print(f"Процесс:              {evidence['process_name']}")
    print()

    print(f"Измерений:            {evidence['pilot_count']}")
    print()

    print(
        f"Среднее BEFORE:       "
        f"{evidence['average_before']:.2f} мин"
    )

    print(
        f"Среднее AFTER:        "
        f"{evidence['average_after']:.2f} мин"
    )

    print(
        f"Среднее улучшение:    "
        f"{evidence['average_improvement']:.2f}%"
    )

    print(
        f"Минимальное улучшение:"
        f" {evidence['min_improvement']:.2f}%"
    )

    print(
        f"Максимальное улучшение:"
        f" {evidence['max_improvement']:.2f}%"
    )

    print()

    if evidence["repeatability"]:
        print("Повторяемость:        CONFIRMED")
    else:
        print("Повторяемость:        NOT YET CONFIRMED")

    print()

    print("=== PILOTS ===")

    for pilot in evidence["pilots"]:
        print(
            f"[{pilot['pilot_id']}] "
            f"BEFORE {pilot['before']:.0f} мин → "
            f"AFTER {pilot['after']:.0f} мин | "
            f"{pilot['improvement']:.2f}%"
        )

    print()

    print("=== EVIDENCE STATEMENT ===")
    print()

    if len(evidence["pilots"]) >= 2:
        print(
            f"В {len(evidence['pilots'])} независимых измерениях "
            f"время процесса сократилось с "
            f"{min(befores := [p['before'] for p in evidence['pilots']]):.0f}–"
            f"{max(befores):.0f} мин "
            f"до "
            f"{min(afters := [p['after'] for p in evidence['pilots']]):.0f}–"
            f"{max(afters):.0f} мин."
        )
    else:
        pilot = evidence["pilots"][0]

        print(
            f"В измерении Pilot #{pilot['pilot_id']} "
            f"время процесса сократилось с "
            f"{pilot['before']:.0f} мин "
            f"до "
            f"{pilot['after']:.0f} мин."
        )

    print()
    print("Evidence status:      PASS")


# ============================================================
# LIST
# ============================================================

def list_audits() -> None:

    audits = load_audits()
    pilots = load_pilots()

    print()
    print("=== A18 EVIDENCE REGISTRY ===")
    print()

    for audit in audits:

        audit_id = audit.get("id")

        completed = 0

        for pilot in pilots:

            if pilot_audit_id(pilot) != audit_id:
                continue

            if pilot.get("status") != "done":
                continue

            before, after = get_measurements(pilot)

            if before is not None and after is not None:
                completed += 1

        print(
            f"[{audit_id}] "
            f"{audit.get('company')} | "
            f"{audit.get('process_name')} | "
            f"measured pilots: {completed}"
        )


# ============================================================
# SYNC
# ============================================================

def sync() -> None:

    audits = load_audits()
    pilots = load_pilots()

    print()
    print("=== A18 EVIDENCE SYNC ===")
    print()

    audit_ids = {
        audit.get("id")
        for audit in audits
    }

    errors = []

    for pilot in pilots:

        audit_id = pilot_audit_id(pilot)

        if audit_id not in audit_ids:
            errors.append(
                f"Pilot #{pilot.get('id')}: "
                f"Audit #{audit_id} не существует"
            )

        if pilot.get("status") == "done":

            before, after = get_measurements(pilot)

            if before is None:
                errors.append(
                    f"Pilot #{pilot.get('id')}: "
                    "BEFORE отсутствует"
                )

            if after is None:
                errors.append(
                    f"Pilot #{pilot.get('id')}: "
                    "AFTER отсутствует"
                )

    print(f"Process Audits: {len(audits)}")
    print(f"Pilots:         {len(pilots)}")

    if errors:

        print()
        print("❌ ERRORS:")

        for error in errors:
            print(f" - {error}")

        print()
        print("SYNC: FAILED")

        raise SystemExit(1)

    print("✅ Связи: OK")
    print("✅ Завершённые измерения: OK")
    print()
    print("SYNC: PASS")


# ============================================================
# CLI
# ============================================================

def usage() -> None:

    print(
        """
A18 OS — Pilot Evidence Engine v1.0

Команды:

  report <audit_id>
      доказательная карточка Process Audit

  list
      список аудитов и количества измеренных пилотов

  sync
      проверка целостности

Примеры:

  python3 modules/a18_market_validation/evidence.py report 1

  python3 modules/a18_market_validation/evidence.py list

  python3 modules/a18_market_validation/evidence.py sync
"""
    )


def main() -> None:

    if len(sys.argv) < 2:
        usage()
        raise SystemExit(1)

    command = sys.argv[1].lower()

    if command == "report":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id.")
            raise SystemExit(1)

        try:
            audit_id = int(sys.argv[2])
        except ValueError:
            print("❌ audit_id должен быть числом.")
            raise SystemExit(1)

        report(audit_id)

    elif command == "list":
        list_audits()

    elif command == "sync":
        sync()

    elif command in {"help", "-h", "--help"}:
        usage()

    else:
        print(f"❌ Неизвестная команда: {command}")
        usage()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
