#!/usr/bin/env python3

import argparse
import sqlite3
from pathlib import Path
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "mustang_depot.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def require_positive(value):
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError(
            "Количество литров должно быть больше нуля"
        )
    return number


def add_movement(
    conn,
    operation_id,
    movement_type,
    fuel,
    quantity,
    location,
    document=None,
    counterparty=None,
    operator=None,
    notes=None,
):
    conn.execute(
        """
        INSERT INTO gsm_movements (
            operation_id,
            movement_type,
            fuel_type,
            quantity_liters,
            location,
            document_no,
            counterparty,
            operator_name,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            operation_id,
            movement_type,
            fuel.strip(),
            quantity,
            location.strip(),
            document,
            counterparty,
            operator,
            notes,
        ),
    )


def command_status(args):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT fuel_type, location, volume_liters, last_update
            FROM gsm_inventory
            ORDER BY fuel_type, location
            """
        ).fetchall()

    print("⛽ MUSTANG | ОСТАТКИ ГСМ")
    print("=" * 64)

    if not rows:
        print("Остатки пока не зарегистрированы.")
        return

    total = 0.0

    for row in rows:
        total += row["volume_liters"]
        print(
            f"{row['fuel_type']} | {row['location']} | "
            f"{row['volume_liters']:,.2f} л | "
            f"{row['last_update']}"
        )

    print("=" * 64)
    print(f"Общий объём: {total:,.2f} л")


def command_receipt(args):
    operation_id = str(uuid4())

    with connect() as conn:
        add_movement(
            conn=conn,
            operation_id=operation_id,
            movement_type="RECEIPT",
            fuel=args.fuel,
            quantity=args.liters,
            location=args.location,
            document=args.document,
            counterparty=args.counterparty,
            operator=args.operator,
            notes=args.notes,
        )
        conn.commit()

    print("🟢 Приход ГСМ зарегистрирован")
    print("Операция:", operation_id)
    print("Топливо:", args.fuel)
    print("Объём:", f"{args.liters:,.2f} л")
    print("Локация:", args.location)


def command_issue(args):
    operation_id = str(uuid4())

    try:
        with connect() as conn:
            add_movement(
                conn=conn,
                operation_id=operation_id,
                movement_type="ISSUE",
                fuel=args.fuel,
                quantity=-args.liters,
                location=args.location,
                document=args.document,
                counterparty=args.counterparty,
                operator=args.operator,
                notes=args.notes,
            )
            conn.commit()

    except sqlite3.IntegrityError as error:
        if "Недостаточный остаток ГСМ" in str(error):
            raise SystemExit(
                "🔴 Выдача отклонена: недостаточный остаток ГСМ"
            )
        raise

    print("🟢 Выдача ГСМ зарегистрирована")
    print("Операция:", operation_id)
    print("Топливо:", args.fuel)
    print("Объём:", f"{args.liters:,.2f} л")
    print("Локация:", args.location)


def command_transfer(args):
    if args.source.strip() == args.destination.strip():
        raise SystemExit(
            "🔴 Исходная и конечная локации совпадают"
        )

    operation_id = str(uuid4())

    try:
        with connect() as conn:
            add_movement(
                conn=conn,
                operation_id=operation_id,
                movement_type="TRANSFER_OUT",
                fuel=args.fuel,
                quantity=-args.liters,
                location=args.source,
                document=args.document,
                operator=args.operator,
                notes=f"Перемещение в {args.destination}",
            )

            add_movement(
                conn=conn,
                operation_id=operation_id,
                movement_type="TRANSFER_IN",
                fuel=args.fuel,
                quantity=args.liters,
                location=args.destination,
                document=args.document,
                operator=args.operator,
                notes=f"Перемещение из {args.source}",
            )

            conn.commit()

    except sqlite3.IntegrityError as error:
        if "Недостаточный остаток ГСМ" in str(error):
            raise SystemExit(
                "🔴 Перемещение отклонено: недостаточный остаток"
            )
        raise

    print("🟢 Перемещение ГСМ завершено")
    print("Операция:", operation_id)
    print(
        f"{args.fuel}: {args.liters:,.2f} л | "
        f"{args.source} → {args.destination}"
    )


def command_history(args):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT
                movement_time,
                movement_type,
                fuel_type,
                quantity_liters,
                location,
                document_no,
                operator_name,
                operation_id
            FROM gsm_movements
            ORDER BY id DESC
            LIMIT ?
            """,
            (args.limit,),
        ).fetchall()

    print("📋 MUSTANG | ИСТОРИЯ ГСМ")
    print("=" * 72)

    if not rows:
        print("Операций пока нет.")
        return

    for row in rows:
        sign = "+" if row["quantity_liters"] > 0 else ""
        print(
            f"{row['movement_time']} | "
            f"{row['movement_type']} | "
            f"{row['fuel_type']} | "
            f"{sign}{row['quantity_liters']:,.2f} л | "
            f"{row['location']}"
        )
        print(
            f"  Документ: {row['document_no'] or '—'} | "
            f"Оператор: {row['operator_name'] or '—'}"
        )
        print(f"  ID: {row['operation_id']}")


def command_risks(args):
    with connect() as conn:
        source_counts = conn.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM gsm_inventory),
                (SELECT COUNT(*) FROM gsm_movements),
                (SELECT COUNT(*) FROM fuel_finance),
                (SELECT COUNT(*) FROM logistics_grid)
            """
        ).fetchone()

        stock = conn.execute(
            """
            SELECT fuel_type, location, volume_liters
            FROM gsm_inventory
            WHERE volume_liters <= ?
            ORDER BY volume_liters
            """,
            (args.threshold,),
        ).fetchall()

        finance = conn.execute(
            """
            SELECT deal_id, debt_amount, risk_level
            FROM fuel_finance
            WHERE debt_amount > 0
               OR UPPER(risk_level) NOT IN ('LOW', 'НИЗКИЙ')
            ORDER BY debt_amount DESC
            """
        ).fetchall()

        routes = conn.execute(
            """
            SELECT driver_name, truck_plate, route_status, destination
            FROM logistics_grid
            WHERE UPPER(route_status) NOT IN (
                'COMPLETED',
                'DELIVERED',
                'ЗАВЕРШЕН',
                'ДОСТАВЛЕНО'
            )
            ORDER BY id DESC
            """
        ).fetchall()

    print("⚠️ MUSTANG | КАРТА РИСКОВ")
    print("=" * 64)

    has_data = any(
        int(value or 0) > 0
        for value in source_counts
    )

    if not has_data:
        print("⚪ РИСКИ НЕ ОЦЕНЕНЫ — НЕТ ДАННЫХ")
        return

    if not stock and not finance and not routes:
        print("🟢 Активных рисков не обнаружено.")
        return

    for row in stock:
        print(
            f"🟠 Низкий остаток: {row['fuel_type']} | "
            f"{row['location']} | {row['volume_liters']:,.2f} л"
        )

    for row in finance:
        print(
            f"🔴 Сделка {row['deal_id'] or '—'} | "
            f"Долг: {row['debt_amount']:,.2f} ₸ | "
            f"Риск: {row['risk_level']}"
        )

    for row in routes:
        print(
            f"🟡 Рейс: {row['truck_plate']} | "
            f"{row['driver_name']} | "
            f"{row['route_status']} | "
            f"{row['destination']}"
        )


def add_common_arguments(parser):
    parser.add_argument("--fuel", required=True)
    parser.add_argument(
        "--liters",
        required=True,
        type=require_positive,
    )
    parser.add_argument("--document")
    parser.add_argument("--operator", default="Сергей Давыдов")
    parser.add_argument("--notes")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Mustang Fuel Console"
    )
    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    status = commands.add_parser("status")
    status.set_defaults(func=command_status)

    receipt = commands.add_parser("receipt")
    add_common_arguments(receipt)
    receipt.add_argument("--location", required=True)
    receipt.add_argument("--counterparty")
    receipt.set_defaults(func=command_receipt)

    issue = commands.add_parser("issue")
    add_common_arguments(issue)
    issue.add_argument("--location", required=True)
    issue.add_argument("--counterparty")
    issue.set_defaults(func=command_issue)

    transfer = commands.add_parser("transfer")
    add_common_arguments(transfer)
    transfer.add_argument("--source", required=True)
    transfer.add_argument("--destination", required=True)
    transfer.set_defaults(func=command_transfer)

    history = commands.add_parser("history")
    history.add_argument("--limit", type=int, default=20)
    history.set_defaults(func=command_history)

    risks = commands.add_parser("risks")
    risks.add_argument("--threshold", type=float, default=5000)
    risks.set_defaults(func=command_risks)

    return parser


def main():
    if not DB_PATH.exists():
        raise SystemExit(f"🔴 База не найдена: {DB_PATH}")

    args = build_parser().parse_args()

    try:
        args.func(args)
    except sqlite3.Error as error:
        raise SystemExit(f"🔴 Ошибка SQLite: {error}")


if __name__ == "__main__":
    main()
