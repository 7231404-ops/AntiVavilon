#!/usr/bin/env python3

"""
A18 KTJ Executive Adapter v1.0

Адаптер между:
    ktj_executive_v1_1.py
и
    A18 OS Executive Layer

Принцип:
    Sovereign DB
        ↓
    KTJ Executive v1.1
        ↓
    A18 KTJ Adapter
        ↓
    A18 OS

ВАЖНО:
- Только чтение.
- БД не изменяет.
- Использует существующий KTJ Executive.
- Не дублирует бизнес-логику аналитики.
"""

from pathlib import Path
import json

import ktj_executive_v1_1


ROOT = Path(__file__).resolve().parent


def get_ktj_executive(
    start_date=None,
    end_date=None,
):
    """
    Возвращает структурированный результат
    для A18 OS.
    """

    data = ktj_executive_v1_1.build_executive_report(
        start_date=start_date,
        end_date=end_date,
    )

    overall = data["overall"]

    risks = data["risks"]

    if risks:
        priority = "HIGH"
    elif overall["deviation"] > 0:
        priority = "MEDIUM"
    else:
        priority = "LOW"

    risk_items = []

    for item in risks:

        risk_items.append({
            "type": "LOCOMOTIVE",
            "name": item["locomotive"],
            "deviation_liters": item["deviation"],
            "deviation_pct": item["pct"],
            "orders": item["orders"],
        })

    return {
        "module": "KTJ",
        "module_version": "1.1",
        "adapter_version": "1.1",

        "source": {
            "database": str(
                ktj_executive_v1_1.DB_PATH
            ),
            "mode": "READ_ONLY",
        },

        "period": data["period"],

        "status": data["status"],

        "priority": priority,

        "metrics": {
            "travel_orders": overall["orders"],
            "norm_liters": overall["norm"],
            "fact_liters": overall["fact"],
            "deviation_liters": overall["deviation"],
            "deviation_pct": overall["pct"],
        },

        "risks": risk_items,

        "risk_count": len(risk_items),

        "writeoff_reasons": data["reasons"],

        "executive_decision": data["decision"],
    }


def get_a18_os_signal(
    start_date=None,
    end_date=None,
):
    """
    Возвращает компактный сигнал
    для исполнительного контура A18 OS.
    """

    report = get_ktj_executive(
        start_date,
        end_date,
    )

    return {
        "domain": "KTJ",
        "status": report["status"],
        "priority": report["priority"],
        "risk_count": report["risk_count"],

        # Детали конкретных рисковых объектов.
        # Передаём их дальше в Decision Router.
        "risks": report.get(
            "risks",
            [],
        ),

        # Агрегаты рассчитываются из конкретных
        # рисковых объектов и являются источником истины
        # для Executive Command Center.
        "deviation_liters": sum(
            risk.get(
                "deviation_liters",
                risk.get(
                    "deviation",
                    0.0,
                ),
            )
            for risk in report.get(
                "risks",
                [],
            )
        ),
        "deviation_pct": max(
            (
                risk.get(
                    "deviation_pct",
                    risk.get(
                        "pct",
                        0.0,
                    ),
                )
                for risk in report.get(
                    "risks",
                    [],
                )
            ),
            default=0.0,
        ),
        "decision": report[
            "executive_decision"
        ],
    }


def main():

    report = get_ktj_executive(
        start_date="2026-08-01",
        end_date="2026-08-03",
    )

    print(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
