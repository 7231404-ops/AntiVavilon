#!/usr/bin/env python3

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEMO_DB = BASE_DIR / "data" / "kazneft_demo.db"


def connect():
    conn = sqlite3.connect(DEMO_DB)
    conn.row_factory = sqlite3.Row
    return conn


def kazneft_demo_text():
    try:
        with connect() as conn:
            inventory = conn.execute("""
                SELECT fuel_type, volume_liters, location
                FROM gsm_inventory
                ORDER BY volume_liters DESC
            """).fetchall()

            routes = conn.execute("""
                SELECT
                    driver_name,
                    truck_plate,
                    route_status,
                    destination
                FROM logistics_grid
                ORDER BY id
            """).fetchall()

            finance = conn.execute("""
                SELECT
                    deal_id,
                    margin_percentage,
                    debt_amount,
                    risk_level
                FROM fuel_finance
                ORDER BY id
            """).fetchall()

            meta = dict(
                conn.execute("""
                    SELECT key, value
                    FROM demo_meta
                """).fetchall()
            )

        total_stock = sum(
            float(row["volume_liters"])
            for row in inventory
        )

        total_debt = sum(
            float(row["debt_amount"])
            for row in finance
        )

        average_margin = (
            sum(float(row["margin_percentage"]) for row in finance)
            / len(finance)
            if finance else 0
        )

        active_routes = [
            row for row in routes
            if row["route_status"].upper() != "ДОСТАВЛЕНО"
        ]

        delayed_routes = [
            row for row in routes
            if "ЗАДЕРЖ" in row["route_status"].upper()
        ]

        low_stock = [
            row for row in inventory
            if float(row["volume_liters"]) <= 5000
        ]

        risky_deals = [
            row for row in finance
            if row["risk_level"].upper() in ("HIGH", "MEDIUM")
        ]

        lines = [
            "🧪 KAZNEFT AI CONSOLE | DEMO",
            "────────────────────────────",
            "⚠️ Синтетические демонстрационные данные",
            "",
            "⛽ ТОПЛИВНЫЙ БАЛАНС",
            f"Общий остаток: {total_stock:,.0f} л",
        ]

        for row in inventory:
            lines.append(
                f"• {row['fuel_type']}: "
                f"{float(row['volume_liters']):,.0f} л "
                f"({row['location']})"
            )

        lines.extend([
            "",
            "🚛 ЛОГИСТИКА",
            f"Всего рейсов: {len(routes)}",
            f"Активных: {len(active_routes)}",
            f"С задержкой: {len(delayed_routes)}",
        ])

        for row in active_routes:
            lines.append(
                f"• {row['truck_plate']} → "
                f"{row['destination']} | "
                f"{row['route_status']}"
            )

        lines.extend([
            "",
            "💰 ФИНАНСЫ",
            f"Средняя маржа: {average_margin:.1f}%",
            f"Дебиторка: {total_debt:,.0f} ₸",
            f"Рисковых сделок: {len(risky_deals)}",
            "",
            "🧠 ИИ-ПРЕДУПРЕЖДЕНИЯ",
        ])

        alerts = []

        for row in low_stock:
            alerts.append(
                f"🟠 Пополнить {row['fuel_type']}: "
                f"остаток {float(row['volume_liters']):,.0f} л"
            )

        for row in delayed_routes:
            alerts.append(
                f"🔴 Проверить рейс {row['truck_plate']}: "
                f"задержка по направлению {row['destination']}"
            )

        for row in risky_deals:
            alerts.append(
                f"🔴 Сделка {row['deal_id']}: "
                f"долг {float(row['debt_amount']):,.0f} ₸, "
                f"риск {row['risk_level']}"
            )

        if alerts:
            lines.extend(alerts)
        else:
            lines.append("🟢 Критических отклонений нет")

        lines.extend([
            "",
            "────────────────────────────",
            f"Срез сформирован: {meta.get('generated_at', '—')}",
            "DEMO: данные не принадлежат реальной компании",
        ])

        return "\n".join(lines)

    except sqlite3.Error as error:
        return f"🔴 Ошибка Kazneft Demo Console:\n{error}"
