#!/usr/bin/env python3

"""
A18 Capital Allocation Simulator V1.0

Simulates budget allocation decisions.

Factors:
- Economic effect
- Risk level
- Strategic importance

Outputs:
- allocation priority
- recommended budget share
- executive guidance

OPERATIONAL
"""

import json
from datetime import datetime


def simulate(total_budget=100000000):

    projects = [
        {
            "name": "Оптимизация закупок",
            "area": "PROCUREMENT",
            "effect": 90,
            "risk": 20,
            "strategy": 80
        },
        {
            "name": "Обучение персонала депо",
            "area": "EDUCATION",
            "effect": 70,
            "risk": 10,
            "strategy": 95
        },
        {
            "name": "Модернизация инфраструктуры",
            "area": "INFRASTRUCTURE",
            "effect": 80,
            "risk": 40,
            "strategy": 90
        }
    ]


    scored = []

    for project in projects:

        score = (
            project["effect"] * 0.45
            +
            (100 - project["risk"]) * 0.25
            +
            project["strategy"] * 0.30
        )

        scored.append({

            "project":
                project["name"],

            "area":
                project["area"],

            "effect_score":
                project["effect"],

            "risk_score":
                project["risk"],

            "strategy_score":
                project["strategy"],

            "investment_score":
                round(score, 2)

        })


    total_score = sum(
        x["investment_score"]
        for x in scored
    )


    allocation = []

    for item in scored:

        share = round(
            item["investment_score"]
            /
            total_score
            *
            100,
            2
        )

        amount = round(
            total_budget
            *
            share
            /
            100
        )

        allocation.append({

            "project":
                item["project"],

            "area":
                item["area"],

            "allocation_percent":
                share,

            "recommended_budget":
                amount,

            "investment_score":
                item["investment_score"]

        })


    allocation.sort(
        key=lambda x:
            x["investment_score"],
        reverse=True
    )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Capital Allocation Simulator V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "SIMULATION",

        "total_budget":
            total_budget,

        "projects":
            len(allocation),

        "strategy":
            "ALLOCATE_BY_VALUE_RISK_AND_IMPACT",

        "allocation":
            allocation,

        "executive_message":
            "CAPITAL_SHOULD_FOLLOW_LONG_TERM_VALUE"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            simulate(),
            ensure_ascii=False,
            indent=2
        )
    )
