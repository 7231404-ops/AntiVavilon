#!/usr/bin/env python3

"""
A18 KTJ Executive v1.1

Read-only управленческий аналитический слой.

Источник:
    data/mustang_depot.db

Не изменяет БД.
"""

import sqlite3
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "mustang_depot.db"

RISK_THRESHOLD = 5.0


def get_connection():
    return sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True,
    )


def get_period_metrics(start_date=None, end_date=None):

    conn = get_connection()

    where = ""
    params = []

    if start_date and end_date:
        where = "WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]

    row = conn.execute(
        f"""
        SELECT
            COUNT(*),
            COALESCE(SUM(norm_liters), 0),
            COALESCE(SUM(fact_liters), 0)
        FROM travel_orders
        {where}
        """,
        params,
    ).fetchone()

    conn.close()

    orders = row[0]
    norm = float(row[1])
    fact = float(row[2])

    deviation = fact - norm

    pct = (
        deviation / norm * 100
        if norm
        else 0
    )

    return {
        "orders": orders,
        "norm": norm,
        "fact": fact,
        "deviation": deviation,
        "pct": pct,
    }


def get_locomotive_risks(start_date=None, end_date=None):

    conn = get_connection()

    where = ""
    params = []

    if start_date and end_date:
        where = "WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]

    rows = conn.execute(
        f"""
        SELECT
            locomotive,
            COUNT(*),
            SUM(norm_liters),
            SUM(fact_liters)
        FROM travel_orders
        {where}
        GROUP BY locomotive
        ORDER BY
            (SUM(fact_liters) - SUM(norm_liters)) DESC
        """,
        params,
    ).fetchall()

    conn.close()

    result = []

    for row in rows:

        norm = float(row[2] or 0)
        fact = float(row[3] or 0)

        deviation = fact - norm

        pct = (
            deviation / norm * 100
            if norm
            else 0
        )

        result.append({
            "locomotive": row[0],
            "orders": row[1],
            "norm": norm,
            "fact": fact,
            "deviation": deviation,
            "pct": pct,
            "risk": pct >= RISK_THRESHOLD,
        })

    return result


def get_route_risks(start_date=None, end_date=None):

    conn = get_connection()

    where = ""
    params = []

    if start_date and end_date:
        where = "WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]

    rows = conn.execute(
        f"""
        SELECT
            route,
            COUNT(*),
            SUM(norm_liters),
            SUM(fact_liters)
        FROM travel_orders
        {where}
        GROUP BY route
        ORDER BY
            (SUM(fact_liters) - SUM(norm_liters)) DESC
        """,
        params,
    ).fetchall()

    conn.close()

    result = []

    for row in rows:

        norm = float(row[2] or 0)
        fact = float(row[3] or 0)

        deviation = fact - norm

        pct = (
            deviation / norm * 100
            if norm
            else 0
        )

        result.append({
            "route": row[0],
            "orders": row[1],
            "norm": norm,
            "fact": fact,
            "deviation": deviation,
            "pct": pct,
            "risk": pct >= RISK_THRESHOLD,
        })

    return result


def get_writeoff_reasons(start_date=None, end_date=None):

    conn = get_connection()

    where = ""
    params = []

    if start_date and end_date:
        where = "WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]

    rows = conn.execute(
        f"""
        SELECT
            reason,
            COUNT(*),
            SUM(deviation)
        FROM fuel_writeoffs
        {where}
        GROUP BY reason
        ORDER BY SUM(deviation) DESC
        """,
        params,
    ).fetchall()

    conn.close()

    return [
        {
            "reason": row[0] or "Причина не указана",
            "count": row[1],
            "deviation": float(row[2] or 0),
        }
        for row in rows
    ]


def build_executive_report(start_date=None, end_date=None):

    overall = get_period_metrics(
        start_date,
        end_date,
    )

    locomotives = get_locomotive_risks(
        start_date,
        end_date,
    )

    routes = get_route_risks(
        start_date,
        end_date,
    )

    reasons = get_writeoff_reasons(
        start_date,
        end_date,
    )

    risks = [
        x for x in locomotives
        if x["risk"]
    ]

    if overall["deviation"] > 0:
        status = "⚠️ ПЕРЕРАСХОД"
    elif overall["deviation"] < 0:
        status = "✅ ЭКОНОМИЯ"
    else:
        status = "✅ В НОРМЕ"

    if risks:

        decision = (
            "Приоритетное действие: проверить локомотивы "
            "с перерасходом ≥ 5%, сопоставить путевые листы "
            "с фактическим списанием ГСМ и подтвердить причины."
        )

    elif overall["deviation"] > 0:

        decision = (
            "Есть общий перерасход без локомотивов "
            "выше порога риска. Рекомендуется анализ маршрутов "
            "и причин списания ГСМ."
        )

    else:

        decision = (
            "Критических отклонений не выявлено. "
            "Продолжить регулярный контроль."
        )

    return {
        "period": {
            "start": start_date or "все",
            "end": end_date or "все",
        },
        "status": status,
        "overall": overall,
        "locomotives": locomotives,
        "routes": routes,
        "risks": risks,
        "reasons": reasons,
        "decision": decision,
    }


def print_report(start_date=None, end_date=None):

    data = build_executive_report(
        start_date,
        end_date,
    )

    overall = data["overall"]

    print()
    print("=" * 70)
    print("A18 KTJ EXECUTIVE v1.1")
    print("=" * 70)

    print()
    print(
        f"ПЕРИОД: "
        f"{data['period']['start']} — "
        f"{data['period']['end']}"
    )

    print()
    print("1. ОБЩАЯ ЭФФЕКТИВНОСТЬ")
    print("-" * 70)

    print(f"Путевых листов: {overall['orders']}")
    print(f"Норма:          {overall['norm']:.2f} л")
    print(f"Факт:           {overall['fact']:.2f} л")
    print(
        f"Отклонение:     "
        f"{overall['deviation']:+.2f} л "
        f"({overall['pct']:+.1f}%)"
    )

    print()
    print("СТАТУС:", data["status"])

    print()
    print("2. ЛОКОМОТИВЫ")
    print("-" * 70)

    for item in data["locomotives"]:

        marker = "🔴" if item["deviation"] > 0 else "🟢"

        print(
            f"{marker} {item['locomotive']} | "
            f"{item['deviation']:+.1f} л | "
            f"{item['pct']:+.1f}%"
        )

    print()
    print("3. МАРШРУТЫ")
    print("-" * 70)

    for item in data["routes"]:

        marker = "🔴" if item["deviation"] > 0 else "🟢"

        print(
            f"{marker} {item['route']} | "
            f"{item['deviation']:+.1f} л | "
            f"{item['pct']:+.1f}%"
        )

    print()
    print("4. РИСКИ")
    print("-" * 70)

    if data["risks"]:

        for item in data["risks"]:

            print(
                f"🔴 {item['locomotive']} | "
                f"перерасход {item['deviation']:+.1f} л | "
                f"{item['pct']:+.1f}%"
            )

    else:

        print("✅ Рисков выше порога 5% не выявлено.")

    print()
    print("5. ПРИЧИНЫ СПИСАНИЯ")
    print("-" * 70)

    if data["reasons"]:

        for item in data["reasons"]:

            print(
                f"- {item['reason']}: "
                f"{item['count']} операций, "
                f"{item['deviation']:+.1f} л"
            )

    else:

        print("Нет зарегистрированных списаний за период.")

    print()
    print("6. EXECUTIVE DECISION")
    print("-" * 70)

    print(data["decision"])

    print()
    print("=" * 70)
    print("A18 KTJ EXECUTIVE v1.1 COMPLETE")
    print("=" * 70)


if __name__ == "__main__":

    print_report(
        "2026-08-01",
        "2026-08-03",
    )
