#!/usr/bin/env python3
import argparse
import sqlite3
from datetime import date, datetime

from database import connect, initialize
from backup_db import create_backup

def read_number(prompt, default=0):
    while True:
        value = input(prompt).strip().replace(",", ".")
        if not value:
            return default
        try:
            return float(value)
        except ValueError:
            print("❌ Введите число, например 1250.50")

def read_date():
    while True:
        value = input(
            f"Дата акта [{date.today().isoformat()}]: "
        ).strip() or date.today().isoformat()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("❌ Формат даты: ГГГГ-ММ-ДД")

def add_act():
    print("➕ НОВЫЙ АКТ")
    print("====================")

    act_number = input("Номер акта: ").strip()
    if not act_number:
        act_number = datetime.now().strftime(
            "ACT-%Y%m%d-%H%M%S"
        )

    act_date = read_date()
    operation_type = (
        input("Тип операции [приём]: ").strip() or "приём"
    )
    counterparty = input("Контрагент: ").strip()
    product = input("Продукт/ГСМ: ").strip()
    quantity = read_number("Количество [0]: ")
    unit = input("Единица [л]: ").strip() or "л"
    amount = read_number("Сумма, тг [0]: ")
    notes = input("Примечание: ").strip()

    print()
    print("🔎 ПРОВЕРЬТЕ ДАННЫЕ")
    print("=" * 40)
    print(f"Номер: {act_number}")
    print(f"Дата: {act_date}")
    print(f"Операция: {operation_type}")
    print(f"Контрагент: {counterparty or '—'}")
    print(f"Продукт: {product or '—'}")
    print(f"Количество: {quantity:g} {unit}")
    print(f"Сумма: {amount:g} тг")
    print(f"Примечание: {notes or '—'}")
    print()

    confirmation = input(
        "Сохранить акт? Введите ДА: "
    ).strip().lower()

    if confirmation not in ("да", "yes", "y"):
        print("🚫 Сохранение отменено. База не изменена.")
        return

    try:
        with connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO acts (
                    act_number,
                    act_date,
                    operation_type,
                    counterparty,
                    product,
                    quantity,
                    unit,
                    amount,
                    status,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)
                """,
                (
                    act_number,
                    act_date,
                    operation_type,
                    counterparty,
                    product,
                    quantity,
                    unit,
                    amount,
                    notes,
                ),
            )
            act_id = cursor.lastrowid
            conn.execute(
                """
                INSERT INTO event_log (
                    event_type,
                    entity_type,
                    entity_id,
                    details
                )
                VALUES ('act_created', 'act', ?, ?)
                """,
                (act_id, f"Акт {act_number}"),
            )
    except sqlite3.IntegrityError:
        raise SystemExit(
            f"❌ Акт с номером {act_number} уже существует"
        )

    print(f"✅ Акт сохранён: ID {act_id}, № {act_number}")
    create_backup()

def list_acts():
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, act_number, act_date, operation_type,
                   product, quantity, unit, status
            FROM acts
            ORDER BY act_date DESC, id DESC
            """
        ).fetchall()

    if not rows:
        print("📭 Актов пока нет")
        return

    print("📋 ЖУРНАЛ АКТОВ")
    print("=" * 72)
    for row in rows:
        print(
            f"ID {row['id']} | {row['act_date']} | "
            f"№ {row['act_number']} | {row['operation_type']} | "
            f"{row['product']} | {row['quantity']:g} "
            f"{row['unit']} | {row['status']}"
        )

def show_act(act_id):
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM acts WHERE id = ?",
            (act_id,),
        ).fetchone()

    if row is None:
        raise SystemExit(f"❌ Акт ID {act_id} не найден")

    print(f"📄 АКТ ID {row['id']}")
    print("=" * 40)
    labels = {
        "act_number": "Номер",
        "act_date": "Дата",
        "operation_type": "Операция",
        "counterparty": "Контрагент",
        "product": "Продукт",
        "quantity": "Количество",
        "unit": "Единица",
        "amount": "Сумма, тг",
        "status": "Статус",
        "notes": "Примечание",
        "created_at": "Создан",
        "updated_at": "Обновлён",
    }
    for field, label in labels.items():
        print(f"{label}: {row[field]}")

def main():
    initialize()

    parser = argparse.ArgumentParser(
        description="Mustang Core — журнал актов"
    )
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    subparsers.add_parser("add", help="Добавить акт")
    subparsers.add_parser("list", help="Показать журнал")

    show_parser = subparsers.add_parser(
        "show",
        help="Показать один акт",
    )
    show_parser.add_argument("id", type=int)

    args = parser.parse_args()

    if args.command == "add":
        add_act()
    elif args.command == "list":
        list_acts()
    elif args.command == "show":
        show_act(args.id)

if __name__ == "__main__":
    main()
