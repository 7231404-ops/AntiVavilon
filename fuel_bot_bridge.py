import re
#!/usr/bin/env python3

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "mustang_depot.db"
MAX_MESSAGE = 3800


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def trim(text):
    if len(text) <= MAX_MESSAGE:
        return text
    return text[:MAX_MESSAGE - 30] + "\n\n…отчёт сокращён"


def gsm_status_text():
    try:
        with connect() as conn:
            rows = conn.execute("""
                SELECT
                    fuel_type,
                    location,
                    volume_liters,
                    last_update
                FROM gsm_inventory
                ORDER BY fuel_type, location
            """).fetchall()

        lines = [
            "⛽ MUSTANG | ОСТАТКИ ГСМ",
            "────────────────────────",
        ]

        if not rows:
            lines.append("Остатки пока не зарегистрированы.")
            return "\n".join(lines)

        total = 0.0

        for row in rows:
            volume = float(row["volume_liters"])
            total += volume

            lines.extend([
                "",
                f"Топливо: {row['fuel_type']}",
                f"Склад: {row['location']}",
                f"Остаток: {volume:,.2f} л",
                f"Обновлено: {row['last_update']}",
            ])

        lines.extend([
            "",
            "────────────────────────",
            f"Общий объём: {total:,.2f} л",
        ])

        return trim("\n".join(lines))

    except sqlite3.Error as error:
        return f"🔴 Ошибка чтения топливной базы:\n{error}"


def fuel_history_text(limit=10):
    try:
        limit = max(1, min(int(limit), 30))

        with connect() as conn:
            rows = conn.execute("""
                SELECT
                    movement_time,
                    movement_type,
                    fuel_type,
                    quantity_liters,
                    location,
                    document_no,
                    operator_name
                FROM gsm_movements
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        lines = [
            "📋 MUSTANG | ДВИЖЕНИЕ ГСМ",
            "────────────────────────",
        ]

        if not rows:
            lines.append("Операций пока нет.")
            return "\n".join(lines)

        names = {
            "RECEIPT": "Приход",
            "ISSUE": "Выдача",
            "TRANSFER_IN": "Перемещение: приход",
            "TRANSFER_OUT": "Перемещение: расход",
            "ADJUSTMENT": "Корректировка",
        }

        for row in rows:
            quantity = float(row["quantity_liters"])
            sign = "+" if quantity > 0 else ""

            lines.extend([
                "",
                f"{row['movement_time']}",
                (
                    f"{names.get(row['movement_type'], row['movement_type'])}: "
                    f"{sign}{quantity:,.2f} л"
                ),
                f"{row['fuel_type']} | {row['location']}",
                f"Документ: {row['document_no'] or '—'}",
                f"Оператор: {row['operator_name'] or '—'}",
            ])

        return trim("\n".join(lines))

    except (sqlite3.Error, ValueError) as error:
        return f"🔴 Ошибка чтения истории ГСМ:\n{error}"


def fuel_risk_text(threshold=5000):
    try:
        threshold = float(threshold)

        with connect() as conn:
            source_counts = conn.execute("""
                SELECT
                    (SELECT COUNT(*) FROM gsm_inventory),
                    (SELECT COUNT(*) FROM gsm_movements),
                    (SELECT COUNT(*) FROM fuel_finance),
                    (SELECT COUNT(*) FROM logistics_grid)
            """).fetchone()

            stock = conn.execute("""
                SELECT fuel_type, location, volume_liters
                FROM gsm_inventory
                WHERE volume_liters <= ?
                ORDER BY volume_liters
            """, (threshold,)).fetchall()

            finance = conn.execute("""
                SELECT deal_id, debt_amount, risk_level
                FROM fuel_finance
                WHERE debt_amount > 0
                   OR UPPER(risk_level) NOT IN (
                       'LOW',
                       'НИЗКИЙ'
                   )
                ORDER BY debt_amount DESC
            """).fetchall()

            routes = conn.execute("""
                SELECT
                    driver_name,
                    truck_plate,
                    route_status,
                    destination
                FROM logistics_grid
                WHERE UPPER(route_status) NOT IN (
                    'COMPLETED',
                    'DELIVERED',
                    'ЗАВЕРШЕН',
                    'ДОСТАВЛЕНО'
                )
                ORDER BY id DESC
            """).fetchall()

        lines = [
            "⚠️ MUSTANG | КАРТА РИСКОВ",
            "────────────────────────",
        ]

        has_data = any(
            int(value or 0) > 0
            for value in source_counts
        )

        if not has_data:
            lines.append("⚪ РИСКИ НЕ ОЦЕНЕНЫ — НЕТ ДАННЫХ")
            return "\n".join(lines)

        if not stock and not finance and not routes:
            lines.append("🟢 Активных рисков не обнаружено.")
            return "\n".join(lines)

        for row in stock:
            lines.append(
                f"\n🟠 Низкий остаток: {row['fuel_type']}\n"
                f"{row['location']}: "
                f"{float(row['volume_liters']):,.2f} л"
            )

        for row in finance:
            lines.append(
                f"\n🔴 Финансовый риск: сделка {row['deal_id'] or '—'}\n"
                f"Долг: {float(row['debt_amount']):,.2f} ₸\n"
                f"Уровень: {row['risk_level']}"
            )

        for row in routes:
            lines.append(
                f"\n🟡 Незавершённый рейс: {row['truck_plate']}\n"
                f"Водитель: {row['driver_name']}\n"
                f"Статус: {row['route_status']}\n"
                f"Назначение: {row['destination']}"
            )

        return trim("\n".join(lines))

    except (sqlite3.Error, ValueError) as error:
        return f"🔴 Ошибка формирования карты рисков:\n{error}"
