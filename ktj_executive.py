#!/usr/bin/env python3

"""
A18 KTJ Executive v1.0

Read-only аналитический слой над суверенной БД:
    data/mustang_depot.db

ВАЖНО:
- Не изменяет данные.
- Не создаёт записи.
- Не удаляет записи.
- Использует только SELECT.
"""

import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "mustang_depot.db"


def get_connection():
    """
    Открывает БД только для чтения.
    """
    return sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True,
    )


def get_overall_metrics():
    """
    Общие показатели КТЖ.
    """

    conn = get_connection()

    row = conn.execute("""
        SELECT
            COUNT(*) AS orders_count,
            COALESCE(SUM(norm_liters), 0),
            COALESCE(SUM(fact_liters), 0)
        FROM travel_orders
    """).fetchone()

    conn.close()

    orders_count = row[0]
    norm_total = float(row[1])
    fact_total = float(row[2])

    deviation = fact_total - norm_total

    pct = (
        deviation / norm_total * 100
        if norm_total
        else 0
    )

    return {
        "orders_count": orders_count,
        "norm_total": norm_total,
        "fact_total": fact_total,
        "deviation": deviation,
        "deviation_pct": pct,
    }


def get_locomotive_metrics():
    """
    Аналитика по локомотивам.
    """

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            locomotive,
            COUNT(*) AS orders_count,
            COALESCE(SUM(norm_liters), 0) AS norm_total,
            COALESCE(SUM(fact_liters), 0) AS fact_total
        FROM travel_orders
        GROUP BY locomotive
        ORDER BY
            (SUM(fact_liters) - SUM(norm_liters)) DESC
    """).fetchall()

    conn.close()

    result = []

    for row in rows:

        locomotive = row[0]
        orders_count = row[1]
        norm_total = float(row[2])
        fact_total = float(row[3])

        deviation = fact_total - norm_total

        pct = (
            deviation / norm_total * 100
            if norm_total
            else 0
        )

        result.append({
            "locomotive": locomotive,
            "orders_count": orders_count,
            "norm_total": norm_total,
            "fact_total": fact_total,
            "deviation": deviation,
            "deviation_pct": pct,
        })

    return result


def get_route_metrics():
    """
    Аналитика по маршрутам.
    """

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            route,
            COUNT(*) AS orders_count,
            COALESCE(SUM(norm_liters), 0) AS norm_total,
            COALESCE(SUM(fact_liters), 0) AS fact_total
        FROM travel_orders
        GROUP BY route
        ORDER BY
            (SUM(fact_liters) - SUM(norm_liters)) DESC
    """).fetchall()

    conn.close()

    result = []

    for row in rows:

        route = row[0]
        orders_count = row[1]
        norm_total = float(row[2])
        fact_total = float(row[3])

        deviation = fact_total - norm_total

        pct = (
            deviation / norm_total * 100
            if norm_total
            else 0
        )

        result.append({
            "route": route,
            "orders_count": orders_count,
            "norm_total": norm_total,
            "fact_total": fact_total,
            "deviation": deviation,
            "deviation_pct": pct,
        })

    return result


def get_risk_locomotives(threshold_pct=5.0):
    """
    Находит локомотивы с перерасходом выше порога.
    """

    metrics = get_locomotive_metrics()

    return [
        item
        for item in metrics
        if item["deviation_pct"] >= threshold_pct
    ]


def build_executive_summary():
    """
    Формирует Executive-сводку.
    """

    overall = get_overall_metrics()
    locomotives = get_locomotive_metrics()
    routes = get_route_metrics()

    risks = get_risk_locomotives()

    if overall["deviation"] > 0:
        status = "⚠️ ПЕРЕРАСХОД"
    elif overall["deviation"] < 0:
        status = "✅ ЭКОНОМИЯ"
    else:
        status = "✅ В НОРМЕ"

    if risks:
        recommendation = (
            "Провести проверку локомотивов с перерасходом "
            "выше установленного порога и установить причины."
        )
    elif overall["deviation"] > 0:
        recommendation = (
            "Проверить причины общего перерасхода "
            "по маршрутам и локомотивам."
        )
    else:
        recommendation = (
            "Критических отклонений не выявлено. "
            "Продолжить мониторинг."
        )

    return {
        "status": status,
        "overall": overall,
        "locomotives": locomotives,
        "routes": routes,
        "risks": risks,
        "recommendation": recommendation,
    }


def print_executive_report():

    data = build_executive_summary()

    overall = data["overall"]

    print()
    print("=" * 60)
    print("A18 KTJ EXECUTIVE v1.0")
    print("=" * 60)

    print()
    print("СУВЕРЕННАЯ БД:")
    print(DB_PATH)

    print()
    print("ОБЩАЯ СВОДКА")
    print("-" * 60)

    print(f"Путевых листов: {overall['orders_count']}")
    print(f"Норма:          {overall['norm_total']:.2f} л")
    print(f"Факт:           {overall['fact_total']:.2f} л")
    print(
        f"Отклонение:     "
        f"{overall['deviation']:+.2f} л "
        f"({overall['deviation_pct']:+.1f}%)"
    )

    print()
    print("СТАТУС:")
    print(data["status"])

    print()
    print("ПО ЛОКОМОТИВАМ")
    print("-" * 60)

    for item in data["locomotives"]:

        marker = (
            "🔴"
            if item["deviation"] > 0
            else "🟢"
        )

        print(
            f"{marker} {item['locomotive']}: "
            f"норма={item['norm_total']:.1f} л, "
            f"факт={item['fact_total']:.1f} л, "
            f"откл={item['deviation']:+.1f} л "
            f"({item['deviation_pct']:+.1f}%)"
        )

    print()
    print("ПО МАРШРУТАМ")
    print("-" * 60)

    for item in data["routes"]:

        marker = (
            "🔴"
            if item["deviation"] > 0
            else "🟢"
        )

        print(
            f"{marker} {item['route']}: "
            f"норма={item['norm_total']:.1f} л, "
            f"факт={item['fact_total']:.1f} л, "
            f"откл={item['deviation']:+.1f} л "
            f"({item['deviation_pct']:+.1f}%)"
        )

    print()
    print("РИСКИ")
    print("-" * 60)

    if data["risks"]:

        for item in data["risks"]:
            print(
                f"🔴 {item['locomotive']}: "
                f"перерасход "
                f"{item['deviation']:+.1f} л "
                f"({item['deviation_pct']:+.1f}%)"
            )

    else:

        print("✅ Критических рисков не выявлено.")

    print()
    print("EXECUTIVE-РЕШЕНИЕ")
    print("-" * 60)

    print(data["recommendation"])

    print()
    print("=" * 60)
    print("A18 KTJ EXECUTIVE v1.0 COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    print_executive_report()
