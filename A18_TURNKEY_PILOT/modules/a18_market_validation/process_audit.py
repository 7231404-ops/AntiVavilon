#!/usr/bin/env python3
"""
A18 OS — Process Audit Registry v1.2

Реальные бизнес-процессы -> структурированный аудит -> пилот.

Хранилище:
data/market_validation/process_audits.json

Команды:
    test
    add
    add --company ... --contact ... --process ...
    list
    report
    report <id>
    sync
"""

from __future__ import annotations

import argparse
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
DATA_FILE = DATA_DIR / "process_audits.json"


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
    "company",
    "contact",
    "process_name",
    "input_data",
    "current_steps",
    "bottleneck",
    "output_decision",
    "expected_change",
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

    if not DATA_FILE.exists():
        DATA_FILE.write_text(
            "[]\n",
            encoding="utf-8",
        )


def load_audits() -> list[dict[str, Any]]:
    ensure_storage()

    try:
        raw = DATA_FILE.read_text(encoding="utf-8")
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: повреждён JSON: {exc}")
        raise SystemExit(1)

    if not isinstance(data, list):
        print("ERROR: process_audits.json должен содержать массив.")
        raise SystemExit(1)

    return data


def save_audits(audits: list[dict[str, Any]]) -> None:
    ensure_storage()

    tmp_file = DATA_FILE.with_suffix(".json.tmp")

    tmp_file.write_text(
        json.dumps(
            audits,
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    tmp_file.replace(DATA_FILE)


def next_id(audits: list[dict[str, Any]]) -> int:
    ids: list[int] = []

    for audit in audits:
        value = audit.get("id")

        if isinstance(value, int):
            ids.append(value)

        elif isinstance(value, str) and value.isdigit():
            ids.append(int(value))

    return max(ids, default=0) + 1


def clean_input(prompt: str) -> str:
    while True:
        try:
            value = input(prompt).strip()
        except EOFError:
            print()
            print("ERROR: интерактивный ввод недоступен.")
            print()
            print("Используйте non-interactive режим:")
            print(
                "python3 modules/a18_market_validation/"
                "process_audit.py add "
                "--company '...' "
                "--contact '...' "
                "--process '...' "
                "--input-data '...' "
                "--steps '...' "
                "--bottleneck '...' "
                "--decision '...' "
                "--expected-change '...'"
            )
            raise SystemExit(2)

        if value:
            return value

        print("Поле обязательно. Повторите ввод.")


# ============================================================
# VALIDATION
# ============================================================

def validate_audit(audit: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        if field not in audit:
            errors.append(f"missing field: {field}")

    if "id" in audit:
        if not isinstance(audit["id"], int):
            errors.append("id must be integer")

    if "status" in audit:
        if audit["status"] not in ALLOWED_STATUSES:
            errors.append(
                "invalid status: "
                f"{audit['status']} "
                f"(allowed: {', '.join(sorted(ALLOWED_STATUSES))})"
            )

    string_fields = {
        "company",
        "contact",
        "process_name",
        "input_data",
        "current_steps",
        "bottleneck",
        "output_decision",
        "expected_change",
        "created_at",
        "updated_at",
    }

    for field in string_fields:
        if field in audit and not isinstance(audit[field], str):
            errors.append(f"{field} must be string")

    return errors


# ============================================================
# TEST
# ============================================================

def test_mode() -> None:
    audits = load_audits()

    test_company = "TEST_COMPANY"

    existing = [
        audit
        for audit in audits
        if audit.get("company") == test_company
    ]

    if existing:
        audit = existing[0]

        errors = validate_audit(audit)

        if errors:
            print("❌ TEST_COMPANY найдена, но повреждена:")

            for error in errors:
                print(f" - {error}")

            raise SystemExit(1)

        print("ℹ️ TEST_COMPANY уже существует.")
        print("✅ Тестовая запись валидна.")
        print(f"ID: {audit['id']}")
        return

    timestamp = now_iso()

    audit = {
        "id": next_id(audits),
        "company": "TEST_COMPANY",
        "contact": "TEST_CONTACT",
        "process_name": "Отчётность",
        "input_data": "Excel-файлы и ручные данные",
        "current_steps": (
            "Сбор данных → сведение таблиц → "
            "проверка → отчёт"
        ),
        "bottleneck": "Ручной сбор данных",
        "output_decision": "Управленческий отчёт",
        "expected_change": (
            "Сократить ручной сбор и ускорить "
            "получение отчёта"
        ),
        "status": "new",
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    errors = validate_audit(audit)

    if errors:
        print("❌ Ошибка тестовой структуры:")

        for error in errors:
            print(f" - {error}")

        raise SystemExit(1)

    audits.append(audit)
    save_audits(audits)

    print("✅ Тестовый аудит добавлен")
    print(f"ID: {audit['id']}")
    print(f"Файл: {DATA_FILE}")


# ============================================================
# NON-INTERACTIVE ADD
# ============================================================

def add_audit_noninteractive(args: list[str]) -> None:
    parser = argparse.ArgumentParser(
        description="A18 Process Audit — non-interactive mode"
    )

    parser.add_argument("--company", required=True)
    parser.add_argument("--contact", required=True)
    parser.add_argument(
        "--process",
        required=True,
        dest="process_name",
    )
    parser.add_argument(
        "--input-data",
        required=True,
    )
    parser.add_argument(
        "--steps",
        required=True,
    )
    parser.add_argument(
        "--bottleneck",
        required=True,
    )
    parser.add_argument(
        "--decision",
        required=True,
    )
    parser.add_argument(
        "--expected-change",
        required=True,
    )

    parsed = parser.parse_args(args)

    audits = load_audits()

    timestamp = now_iso()

    audit = {
        "id": next_id(audits),
        "company": parsed.company.strip(),
        "contact": parsed.contact.strip(),
        "process_name": parsed.process_name.strip(),
        "input_data": parsed.input_data.strip(),
        "current_steps": parsed.steps.strip(),
        "bottleneck": parsed.bottleneck.strip(),
        "output_decision": parsed.decision.strip(),
        "expected_change": parsed.expected_change.strip(),
        "status": "new",
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    errors = validate_audit(audit)

    if errors:
        print("❌ Аудит не сохранён.")

        for error in errors:
            print(f" - {error}")

        raise SystemExit(1)

    audits.append(audit)
    save_audits(audits)

    print()
    print("✅ REAL PROCESS AUDIT SAVED")
    print(f"ID:       {audit['id']}")
    print(f"Компания: {audit['company']}")
    print(f"Контакт:  {audit['contact']}")
    print(f"Процесс:  {audit['process_name']}")
    print("Статус:   new")
    print()
    print(
        "Следующий шаг:"
        f" python3 modules/a18_market_validation/"
        f"process_audit.py report {audit['id']}"
    )


# ============================================================
# INTERACTIVE ADD
# ============================================================

def add_audit_interactive() -> None:
    audits = load_audits()

    print()
    print("=== A18 PROCESS AUDIT — NEW ===")
    print()
    print("Введите данные реального процесса.")
    print("Никаких паролей, токенов и секретных ключей.")
    print()

    audit_id = next_id(audits)
    timestamp = now_iso()

    audit = {
        "id": audit_id,
        "company": clean_input("Компания: "),
        "contact": clean_input("Контакт: "),
        "process_name": clean_input("Название процесса: "),
        "input_data": clean_input("Какие данные входят: "),
        "current_steps": clean_input(
            "Что человек делает сейчас: "
        ),
        "bottleneck": clean_input(
            "Где задержка или ошибка: "
        ),
        "output_decision": clean_input(
            "Какое решение должно получаться: "
        ),
        "expected_change": clean_input(
            "Что изменится при прозрачном процессе: "
        ),
        "status": "new",
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    errors = validate_audit(audit)

    if errors:
        print()
        print("❌ Аудит не сохранён.")

        for error in errors:
            print(f" - {error}")

        raise SystemExit(1)

    audits.append(audit)
    save_audits(audits)

    print()
    print("✅ Аудит процесса сохранён")
    print(f"ID: {audit_id}")
    print(f"Компания: {audit['company']}")
    print(f"Процесс: {audit['process_name']}")
    print("Статус: new")


# ============================================================
# LIST
# ============================================================

def list_audits() -> None:
    audits = load_audits()

    print()
    print("=== A18 PROCESS AUDITS ===")
    print()

    if not audits:
        print("Аудитов пока нет.")
        return

    for audit in audits:
        print(
            f"[{audit.get('id')}] "
            f"{audit.get('company')} | "
            f"{audit.get('process_name')} | "
            f"{audit.get('status')}"
        )


# ============================================================
# REPORT
# ============================================================

def report(audit_id: int | None = None) -> None:
    audits = load_audits()

    if audit_id is None:
        print()
        print("=== A18 PROCESS AUDIT REGISTRY ===")
        print()
        print(f"Процессов: {len(audits)}")

        status_counts = {
            status: 0
            for status in sorted(ALLOWED_STATUSES)
        }

        for audit in audits:
            status = audit.get("status")

            if status in status_counts:
                status_counts[status] += 1

        print()

        for status, count in status_counts.items():
            print(f"{status}: {count}")

        return

    audit = next(
        (
            item
            for item in audits
            if item.get("id") == audit_id
        ),
        None,
    )

    if audit is None:
        print(
            f"❌ Аудит с ID {audit_id} не найден."
        )
        raise SystemExit(1)

    print()
    print("=== A18 PROCESS AUDIT ===")
    print()

    print(f"ID:                 {audit['id']}")
    print(f"Компания:           {audit['company']}")
    print(f"Контакт:            {audit['contact']}")
    print(f"Процесс:            {audit['process_name']}")
    print()
    print(f"Входные данные:     {audit['input_data']}")
    print(f"Текущие шаги:       {audit['current_steps']}")
    print(f"Задержка/ошибка:     {audit['bottleneck']}")
    print(f"Выходное решение:   {audit['output_decision']}")
    print(
        f"Ожидаемое изменение: "
        f"{audit['expected_change']}"
    )
    print()
    print(f"Статус:             {audit['status']}")
    print(f"Создан:             {audit['created_at']}")
    print(f"Обновлён:           {audit['updated_at']}")


# ============================================================
# SYNC
# ============================================================

def sync() -> None:
    audits = load_audits()

    print()
    print("=== A18 PROCESS AUDIT SYNC ===")
    print()

    errors: list[str] = []
    warnings: list[str] = []

    ids: list[int] = []
    company_process_pairs: set[tuple[str, str]] = set()

    for index, audit in enumerate(audits, start=1):

        validation_errors = validate_audit(audit)

        for error in validation_errors:
            errors.append(
                f"record #{index}: {error}"
            )

        audit_id = audit.get("id")

        if isinstance(audit_id, int):
            if audit_id in ids:
                errors.append(
                    f"duplicate id: {audit_id}"
                )

            ids.append(audit_id)

        pair = (
            str(
                audit.get(
                    "company",
                    "",
                )
            ).strip().lower(),
            str(
                audit.get(
                    "process_name",
                    "",
                )
            ).strip().lower(),
        )

        if pair in company_process_pairs:
            warnings.append(
                "possible duplicate: "
                f"{audit.get('company')} / "
                f"{audit.get('process_name')}"
            )

        company_process_pairs.add(pair)

    print(f"Записей: {len(audits)}")

    if errors:
        print()
        print("❌ ERRORS:")

        for error in errors:
            print(f" - {error}")

    else:
        print("✅ Структура: OK")

    if warnings:
        print()
        print("⚠️ WARNINGS:")

        for warning in warnings:
            print(f" - {warning}")

    else:
        print("✅ Дубликаты: не обнаружены")

    invalid_statuses = [
        audit.get("status")
        for audit in audits
        if audit.get("status")
        not in ALLOWED_STATUSES
    ]

    if invalid_statuses:
        print("❌ Статусы: ERROR")
    else:
        print("✅ Статусы: OK")

    print()

    if errors:
        print("SYNC: FAILED")
        raise SystemExit(1)

    print("SYNC: PASS")


# ============================================================
# CLI
# ============================================================

def usage() -> None:
    print(
        """
A18 OS — Process Audit Registry v1.2

Команды:

  test
      тестовая запись TEST_COMPANY

  add
      интерактивный режим

  add --company ... --contact ... --process ...
      non-interactive режим

  list
      список аудитов

  report
      сводный отчёт

  report <id>
      полная карточка

  sync
      проверка целостности

Пример:

  python3 modules/a18_market_validation/process_audit.py add \\
    --company "TEST CLIENT" \\
    --contact "Иван" \\
    --process "Отчётность" \\
    --input-data "Excel и CSV" \\
    --steps "Сбор → сведение → проверка" \\
    --bottleneck "Ручной сбор" \\
    --decision "Управленческое решение" \\
    --expected-change "Сократить ручной труд"
"""
    )


def main() -> None:
    ensure_storage()

    if len(sys.argv) < 2:
        command = "report"
    else:
        command = sys.argv[1].lower()

    if command == "test":
        test_mode()

    elif command == "add":
        if len(sys.argv) > 2:
            add_audit_noninteractive(
                sys.argv[2:]
            )
        else:
            add_audit_interactive()

    elif command == "list":
        list_audits()

    elif command == "report":

        if len(sys.argv) >= 3:

            try:
                audit_id = int(
                    sys.argv[2]
                )
            except ValueError:
                print(
                    "❌ ID должен быть "
                    "целым числом."
                )
                raise SystemExit(1)

            report(audit_id)

        else:
            report()

    elif command == "sync":
        sync()

    elif command in {
        "help",
        "-h",
        "--help",
    }:
        usage()

    else:
        print(
            f"❌ Неизвестная команда: "
            f"{command}"
        )
        usage()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
