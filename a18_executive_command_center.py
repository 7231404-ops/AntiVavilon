#!/usr/bin/env python3

"""
A18 OS Executive Command Center v1.0

Единая read-only точка управленческого контроля.

Архитектура:

    Sovereign DB
         ↓
    KTJ Executive
         ↓
    KTJ Adapter
         ↓
    Decision Router
         ↓
    Executive Command Center

ВАЖНО:

- БД не изменяет.
- Не создаёт записи.
- Не удаляет записи.
- Использует существующий Decision Router.
- Формирует структурированный Executive Report.
"""

import json
from pathlib import Path

import a18_decision_router


ROOT = Path(__file__).resolve().parent

VERSION = "1.1"


def get_ktj_decision(
    start_date=None,
    end_date=None,
):
    """
    Получает решение KTJ через существующий
    A18 OS Decision Router.
    """

    return a18_decision_router.route_ktj_signal(
        start_date=start_date,
        end_date=end_date,
    )


def build_command_center(
    start_date=None,
    end_date=None,
):
    """
    Формирует единый Executive Command Center.
    """

    ktj = get_ktj_decision(
        start_date=start_date,
        end_date=end_date,
    )

    risks = []

    if ktj["risk_count"] > 0:

        # Сохраняем детали конкретных рисковых объектов
        # из Decision Router / KTJ Adapter.
        ktj_risks = ktj.get(
            "risks",
            [],
        )

        if ktj_risks:

            for risk in ktj_risks:

                risks.append({
                    "domain": "KTJ",
                    "type": risk.get(
                        "type",
                        "UNKNOWN",
                    ),
                    "name": risk.get(
                        "name",
                        "UNKNOWN",
                    ),
                    "priority": ktj["priority"],
                    "status": ktj["status"],
                    "action": ktj["action"],
                    "risk_count": 1,
                    "orders": risk.get(
                        "orders",
                        0,
                    ),
                    "deviation_liters": risk.get(
                        "deviation_liters",
                        0.0,
                    ),
                    "deviation_pct": risk.get(
                        "deviation_pct",
                        0.0,
                    ),
                    "reason": ktj["reason"],
                    "required_action": ktj[
                        "required_action"
                    ],
                })

        else:

            # Fallback для обратной совместимости.
            risks.append({
                "domain": "KTJ",
                "priority": ktj["priority"],
                "status": ktj["status"],
                "action": ktj["action"],
                "risk_count": ktj["risk_count"],
                "deviation_liters": ktj[
                    "deviation_liters"
                ],
                "deviation_pct": ktj[
                    "deviation_pct"
                ],
                "reason": ktj["reason"],
                "required_action": ktj[
                    "required_action"
                ],
            })

    priorities = {
        "CRITICAL": 4,
        "HIGH": 3,
        "MEDIUM": 2,
        "LOW": 1,
    }

    risks.sort(
        key=lambda item: priorities.get(
            item["priority"],
            0,
        ),
        reverse=True,
    )

    if any(
        item["priority"] == "CRITICAL"
        for item in risks
    ):
        overall_status = "CRITICAL"

    elif any(
        item["priority"] == "HIGH"
        for item in risks
    ):
        overall_status = "NORMAL_WITH_RISK"

    elif any(
        item["priority"] == "MEDIUM"
        for item in risks
    ):
        overall_status = "ATTENTION_REQUIRED"

    else:
        overall_status = "NORMAL"

    if risks:

        top = risks[0]

        next_action = (
            top["required_action"]
        )

        top_priority = {
            "domain": top["domain"],
            "priority": top["priority"],
            "action": top["action"],
            "reason": top["reason"],
        }

    else:

        next_action = (
            "Критических управленческих рисков "
            "не выявлено. Продолжить мониторинг."
        )

        top_priority = None

    return {
        "system": "A18 OS",
        "component": (
            "Executive Command Center"
        ),
        "version": VERSION,

        "mode": "READ_ONLY",

        "period": {
            "start": (
                start_date
                if start_date
                else "все"
            ),
            "end": (
                end_date
                if end_date
                else "все"
            ),
        },

        "overall_status": (
            overall_status
        ),

        "risk_count": len(risks),

        "top_priority": top_priority,

        "next_action": next_action,

        "domains": {
            "KTJ": {
                "status": ktj["status"],
                "priority": ktj["priority"],
                "action": ktj["action"],
                "risk_count": ktj[
                    "risk_count"
                ],
                "deviation_liters": ktj[
                    "deviation_liters"
                ],
                "deviation_pct": ktj[
                    "deviation_pct"
                ],
            },
        },

        "risks": risks,

        "source": {
            "decision_router": (
                "a18_decision_router"
            ),
            "router_version": "1.1",
            "mode": "READ_ONLY",
        },
    }


def print_command_center(
    start_date=None,
    end_date=None,
):

    report = build_command_center(
        start_date=start_date,
        end_date=end_date,
    )

    print()
    print("=" * 75)
    print(
        "A18 OS EXECUTIVE COMMAND CENTER v1.1"
    )
    print("=" * 75)

    print()
    print("СИСТЕМА:", report["system"])
    print(
        "КОМПОНЕНТ:",
        report["component"],
    )

    print()
    print("ПЕРИОД")
    print("-" * 75)

    print(
        f"{report['period']['start']} — "
        f"{report['period']['end']}"
    )

    print()
    print("ОБЩИЙ СТАТУС")
    print("-" * 75)

    print(
        report["overall_status"]
    )

    print()
    print("КОЛИЧЕСТВО РИСКОВ")
    print("-" * 75)

    print(
        report["risk_count"]
    )

    print()
    print("TOP PRIORITY")
    print("-" * 75)

    if report["top_priority"]:

        top = report["top_priority"]

        print(
            f"Домен: {top['domain']}"
        )

        print(
            f"Приоритет: {top['priority']}"
        )

        print(
            f"Действие: {top['action']}"
        )

        print(
            f"Причина: {top['reason']}"
        )

    else:

        print(
            "Критических приоритетов нет."
        )

    print()
    print("ДОМЕНЫ")
    print("-" * 75)

    for name, data in report[
        "domains"
    ].items():

        print(
            f"{name}: "
            f"status={data['status']} | "
            f"priority={data['priority']} | "
            f"action={data['action']} | "
            f"risks={data['risk_count']}"
        )

    print()
    print("NEXT ACTION")
    print("-" * 75)

    print(
        report["next_action"]
    )

    print()
    print("EXECUTIVE RISKS")
    print("-" * 75)

    if report["risks"]:

        for index, risk in enumerate(
            report["risks"],
            start=1,
        ):

            print(
                f"{index}. "
                f"{risk['domain']} | "
                f"{risk['priority']} | "
                f"{risk['action']} | "
                f"рисков={risk['risk_count']}"
            )

    else:

        print(
            "Риски отсутствуют."
        )

    print()
    print("=" * 75)
    print(
        "A18 OS EXECUTIVE COMMAND CENTER "
        "v1.1 COMPLETE"
    )
    print("=" * 75)


def main():

    print_command_center(
        start_date="2026-08-01",
        end_date="2026-08-03",
    )


if __name__ == "__main__":
    main()
