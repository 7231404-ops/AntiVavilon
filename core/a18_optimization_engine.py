#!/usr/bin/env python3

"""
A18.SYSTEMS
Optimization Engine v1.0

Strategic choice and scenario optimization layer.

Выбирает оптимальный путь развития
на основе:
- эффекта
- риска
- стоимости
- готовности предприятия
"""

import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"

OUTPUT = LOG_DIR / "a18_optimization_report.json"



def optimize():

    scenarios = [

        {
            "name":
                "Оптимизация процесса",

            "effect":
                30,

            "risk":
                20,

            "cost":
                15,

            "priority":
                "HIGH"
        },

        {
            "name":
                "Автоматизация KPI",

            "effect":
                25,

            "risk":
                10,

            "cost":
                20,

            "priority":
                "HIGH"
        },

        {
            "name":
                "Полная цифровая трансформация",

            "effect":
                50,

            "risk":
                60,

            "cost":
                70,

            "priority":
                "MEDIUM"
        }

    ]


    for item in scenarios:

        item["score"] = (
            item["effect"]
            - item["risk"] * 0.4
            - item["cost"] * 0.3
        )


    best = max(
        scenarios,
        key=lambda x: x["score"]
    )


    report = {

        "timestamp":
            datetime.now().isoformat(),

        "system":
            "A18.SYSTEMS",

        "layer":
            "Optimization Engine",


        "input":

            {
                "simulation":
                    "CONNECTED",

                "knowledge_graph":
                    "ACTIVE",

                "advisor":
                    "ONLINE"
            },


        "scenarios":
            scenarios,


        "optimal_choice":

            {
                "scenario":
                    best["name"],

                "score":
                    round(
                        best["score"],
                        2
                    ),

                "recommendation":
                    "START PILOT"
            },


        "strategy":

            "Сначала доказать эффект. Потом масштабировать.",


        "status":

            "A18 OPTIMIZATION ENGINE ONLINE"

    }


    OUTPUT.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


    return report



if __name__ == "__main__":

    print("\n=== A18 OPTIMIZATION ENGINE v1.0 ===\n")

    result = optimize()

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        )
    )

    print(
        "\nREPORT:",
        OUTPUT
    )
