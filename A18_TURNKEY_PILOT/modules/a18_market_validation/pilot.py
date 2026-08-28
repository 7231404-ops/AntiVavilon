#!/usr/bin/env python3
"""
A18 OS — Pilot Measurement Registry v1.0

Связывает Process Audit с измеримым пилотом.

Хранилище:
data/market_validation/pilots.json

Команды:
    create <audit_id>
    list
    report <pilot_id>
    measure <pilot_id> before <minutes>
    measure <pilot_id> after <minutes>
    complete <pilot_id>
    sync
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "market_validation"
AUDIT_FILE = DATA_DIR / "process_audits.json"
PILOT_FILE = DATA_DIR / "pilots.json"


# ============================================================
# CONSTANTS
# ============================================================

ALLOWED_STATUSES = {
    "new",
    "in_progress",
    "done",
}

REQUIRED_FIELDS = [
    "id",
    "audit_id",
    "company",
    "process_name",
    "baseline_minutes",
    "after_minutes",
    "improvement_percent",
    "status",
    "created_at",
    "updated_at",
]


# ============================================================
# HELPERS
# ============================================================

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_storage() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not PILOT_FILE.exists():
        PILOT_FILE.write_text(
            "[]\n",
            encoding="utf-8",
        )


def load_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []

    try:
        data = json.loads(
            path.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as exc:
        print(f"ERROR: повреждён JSON: {path}")
        print(exc)
        raise SystemExit(1)

    if not isinstance(data, list):
        print(f"ERROR: {path} должен содержать массив.")
        raise SystemExit(1)

    return data


def save_pilots(pilots: list[dict[str, Any]]) -> None:
    ensure_storage()

    tmp = PILOT_FILE.with_suffix(".json.tmp")

    tmp.write_text(
        json.dumps(
            pilots,
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    tmp.replace(PILOT_FILE)


def next_id(pilots: list[dict[str, Any]]) -> int:
    ids = [
        item["id"]
        for item in pilots
        if isinstance(item.get("id"), int)
    ]

    return max(ids, default=0) + 1


def find_audit(audit_id: int) -> dict[str, Any] | None:
    audits = load_json(AUDIT_FILE)

    for audit in audits:
        if audit.get("id") == audit_id:
            return audit

    return None


def find_pilot(pilots: list[dict[str, Any]], pilot_id: int):
    for pilot in pilots:
        if pilot.get("id") == pilot_id:
            return pilot

    return None


# ============================================================
# CALCULATION
# ============================================================

def calculate_improvement(
    before: int | None,
    after: int | None,
) -> float | None:
    if before is None or after is None:
        return None

    if before <= 0:
        return None

    return round(
        ((before - after) / before) * 100,
        2,
    )


# ============================================================
# VALIDATION
# ============================================================

def validate_pilot(pilot: dict[str, Any]) -> list[str]:
    errors = []

    for field in REQUIRED_FIELDS:
        if field not in pilot:
            errors.append(f"missing field: {field}")

    if not isinstance(pilot.get("id"), int):
        errors.append("id must be integer")

    if not isinstance(pilot.get("audit_id"), int):
        errors.append("audit_id must be integer")

    if pilot.get("status") not in ALLOWED_STATUSES:
        errors.append(
            f"invalid status: {pilot.get('status')}"
        )

    for field in (
        "baseline_minutes",
        "after_minutes",
    ):
        value = pilot.get(field)

        if value is not None:
            if not isinstance(value, int):
                errors.append(
                    f"{field} must be integer or null"
                )
            elif value < 0:
                errors.append(
                    f"{field} must be >= 0"
                )

    improvement = pilot.get("improvement_percent")

    if improvement is not None:
        if not isinstance(
            improvement,
            (int, float),
        ):
            errors.append(
                "improvement_percent must be number or null"
            )

    return errors


# ============================================================
# CREATE
# ============================================================

def create_pilot(audit_id: int) -> None:
    audit = find_audit(audit_id)

    if audit is None:
        print(
            f"❌ Process Audit ID {audit_id} не найден."
        )
        raise SystemExit(1)

    pilots = load_json(PILOT_FILE)

    existing = [
        pilot
        for pilot in pilots
        if pilot.get("audit_id") == audit_id
        and pilot.get("status") != "done"
    ]

    if existing:
        pilot = existing[0]

        print("⚠️ Активный пилот уже существует.")
        print(f"Pilot ID: {pilot['id']}")
        print(f"Компания: {pilot['company']}")
        print(f"Процесс: {pilot['process_name']}")
        return

    timestamp = now_iso()

    pilot = {
        "id": next_id(pilots),
        "audit_id": audit_id,
        "company": audit["company"],
        "process_name": audit["process_name"],
        "baseline_minutes": None,
        "after_minutes": None,
        "improvement_percent": None,
        "status": "new",
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    errors = validate_pilot(pilot)

    if errors:
        print("❌ Ошибка структуры пилота.")

        for error in errors:
            print(f" - {error}")

        raise SystemExit(1)

    pilots.append(pilot)
    save_pilots(pilots)

    print()
    print("✅ PILOT CREATED")
    print(f"Pilot ID: {pilot['id']}")
    print(f"Audit ID: {audit_id}")
    print(f"Компания: {pilot['company']}")
    print(f"Процесс:  {pilot['process_name']}")
    print()
    print("Следующий шаг:")
    print(
        f"python3 modules/a18_market_validation/"
        f"pilot.py measure {pilot['id']} before <minutes>"
    )


# ============================================================
# MEASURE
# ============================================================

def measure(
    pilot_id: int,
    phase: str,
    minutes: int,
) -> None:
    pilots = load_json(PILOT_FILE)

    pilot = find_pilot(pilots, pilot_id)

    if pilot is None:
        print(
            f"❌ Pilot ID {pilot_id} не найден."
        )
        raise SystemExit(1)

    if minutes < 0:
        print("❌ Время не может быть отрицательным.")
        raise SystemExit(1)

    if phase == "before":
        pilot["baseline_minutes"] = minutes

    elif phase == "after":
        pilot["after_minutes"] = minutes

    else:
        print(
            "❌ Фаза должна быть before или after."
        )
        raise SystemExit(1)

    pilot["improvement_percent"] = calculate_improvement(
        pilot.get("baseline_minutes"),
        pilot.get("after_minutes"),
    )

    if (
        pilot.get("baseline_minutes") is not None
        and pilot.get("after_minutes") is None
    ):
        pilot["status"] = "in_progress"

    elif (
        pilot.get("baseline_minutes") is not None
        and pilot.get("after_minutes") is not None
    ):
        pilot["status"] = "in_progress"

    pilot["updated_at"] = now_iso()

    errors = validate_pilot(pilot)

    if errors:
        print("❌ Ошибка валидации.")

        for error in errors:
            print(f" - {error}")

        raise SystemExit(1)

    save_pilots(pilots)

    print()
    print("✅ MEASUREMENT SAVED")
    print(f"Pilot ID: {pilot_id}")
    print(f"Phase:    {phase}")
    print(f"Minutes:  {minutes}")

    if pilot["improvement_percent"] is not None:
        print(
            "Improvement: "
            f"{pilot['improvement_percent']}%"
        )


# ============================================================
# COMPLETE
# ============================================================

def complete(pilot_id: int) -> None:
    pilots = load_json(PILOT_FILE)

    pilot = find_pilot(pilots, pilot_id)

    if pilot is None:
        print(
            f"❌ Pilot ID {pilot_id} не найден."
        )
        raise SystemExit(1)

    if pilot.get("baseline_minutes") is None:
        print(
            "❌ Нельзя завершить пилот:"
            " отсутствует BEFORE measurement."
        )
        raise SystemExit(1)

    if pilot.get("after_minutes") is None:
        print(
            "❌ Нельзя завершить пилот:"
            " отсутствует AFTER measurement."
        )
        raise SystemExit(1)

    pilot["status"] = "done"
    pilot["updated_at"] = now_iso()

    save_pilots(pilots)

    print()
    print("✅ PILOT COMPLETED")
    print(f"Pilot ID: {pilot_id}")
    print(f"Improvement: {pilot['improvement_percent']}%")


# ============================================================
# LIST
# ============================================================

def list_pilots() -> None:
    pilots = load_json(PILOT_FILE)

    print()
    print("=== A18 PILOTS ===")
    print()

    if not pilots:
        print("Пилотов пока нет.")
        return

    for pilot in pilots:
        improvement = pilot.get(
            "improvement_percent"
        )

        improvement_text = (
            f"{improvement}%"
            if improvement is not None
            else "-"
        )

        print(
            f"[{pilot['id']}] "
            f"{pilot['company']} | "
            f"{pilot['process_name']} | "
            f"{pilot['status']} | "
            f"{improvement_text}"
        )


# ============================================================
# REPORT
# ============================================================

def report(pilot_id: int) -> None:
    pilots = load_json(PILOT_FILE)

    pilot = find_pilot(pilots, pilot_id)

    if pilot is None:
        print(
            f"❌ Pilot ID {pilot_id} не найден."
        )
        raise SystemExit(1)

    print()
    print("=== A18 PILOT REPORT ===")
    print()

    print(f"Pilot ID:           {pilot['id']}")
    print(f"Audit ID:            {pilot['audit_id']}")
    print(f"Компания:            {pilot['company']}")
    print(f"Процесс:             {pilot['process_name']}")
    print()

    print(
        "BEFORE:              "
        f"{pilot['baseline_minutes']} мин"
    )

    print(
        "AFTER:               "
        f"{pilot['after_minutes']} мин"
    )

    print(
        "Улучшение:           "
        f"{pilot['improvement_percent']}%"
    )

    print()
    print(f"Статус:              {pilot['status']}")
    print(f"Создан:              {pilot['created_at']}")
    print(f"Обновлён:            {pilot['updated_at']}")


# ============================================================
# SYNC
# ============================================================

def sync() -> None:
    pilots = load_json(PILOT_FILE)

    print()
    print("=== A18 PILOT SYNC ===")
    print()

    errors = []
    ids: set[int] = set()

    for index, pilot in enumerate(
        pilots,
        start=1,
    ):
        validation_errors = validate_pilot(
            pilot
        )

        for error in validation_errors:
            errors.append(
                f"record #{index}: {error}"
            )

        pilot_id = pilot.get("id")

        if isinstance(pilot_id, int):
            if pilot_id in ids:
                errors.append(
                    f"duplicate id: {pilot_id}"
                )

            ids.add(pilot_id)

        audit_id = pilot.get("audit_id")

        if isinstance(audit_id, int):
            if find_audit(audit_id) is None:
                errors.append(
                    f"record #{index}: "
                    f"audit_id {audit_id} not found"
                )

    print(f"Пилотов: {len(pilots)}")

    if errors:
        print()
        print("❌ ERRORS:")

        for error in errors:
            print(f" - {error}")

        print()
        print("SYNC: FAILED")
        raise SystemExit(1)

    print("✅ Структура: OK")
    print("✅ ID: OK")
    print("✅ Связь с Process Audit: OK")
    print()
    print("SYNC: PASS")


# ============================================================
# CLI
# ============================================================

def usage() -> None:
    print(
        """
A18 OS — Pilot Measurement Registry v1.0

Команды:

  create <audit_id>
      создать пилот из Process Audit

  list
      список пилотов

  report <pilot_id>
      полный отчёт

  measure <pilot_id> before <minutes>
      записать BEFORE

  measure <pilot_id> after <minutes>
      записать AFTER

  complete <pilot_id>
      завершить пилот

  sync
      проверить целостность

Пример:

  python3 modules/a18_market_validation/pilot.py create 1

  python3 modules/a18_market_validation/pilot.py \
      measure 1 before 240

  python3 modules/a18_market_validation/pilot.py \
      measure 1 after 30

  python3 modules/a18_market_validation/pilot.py \
      complete 1
"""
    )


# ============================================================
# MAIN
# ============================================================

def main() -> None:
    ensure_storage()

    if len(sys.argv) < 2:
        usage()
        raise SystemExit(1)

    command = sys.argv[1].lower()

    if command == "create":
        if len(sys.argv) != 3:
            print("Использование: create <audit_id>")
            raise SystemExit(1)

        create_pilot(int(sys.argv[2]))

    elif command == "list":
        list_pilots()

    elif command == "report":
        if len(sys.argv) != 3:
            print("Использование: report <pilot_id>")
            raise SystemExit(1)

        report(int(sys.argv[2]))

    elif command == "measure":
        if len(sys.argv) != 5:
            print(
                "Использование: "
                "measure <pilot_id> before|after <minutes>"
            )
            raise SystemExit(1)

        pilot_id = int(sys.argv[2])
        phase = sys.argv[3].lower()
        minutes = int(sys.argv[4])

        measure(
            pilot_id,
            phase,
            minutes,
        )

    elif command == "complete":
        if len(sys.argv) != 3:
            print("Использование: complete <pilot_id>")
            raise SystemExit(1)

        complete(int(sys.argv[2]))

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
