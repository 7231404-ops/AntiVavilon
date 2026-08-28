#!/usr/bin/env python3

"""
A18 ROI Intelligence Engine V1.0

Calculates enterprise economic impact.

Measures:
- avoided losses
- optimization effect
- risk value
- ROI potential

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DB = ROOT / "data" / "a18_roi_cases.json"


def load():

    if not DB.exists():
        return []

    return json.loads(
        DB.read_text(
            encoding="utf-8"
        )
    )


def save(data):

    DB.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def add_case(
    name,
    investment,
    saved_cost,
    avoided_loss,
    revenue_gain
):

    cases = load()

    case = {

        "id": len(cases) + 1,

        "name": name,

        "investment": investment,

        "saved_cost": saved_cost,

        "avoided_loss": avoided_loss,

        "revenue_gain": revenue_gain,

        "created":
            datetime.now().isoformat()
    }

    cases.append(case)

    save(cases)

    return case


def analyze():

    cases = load()

    total_effect = 0
    total_investment = 0

    opportunities = []

    for case in cases:

        effect = (
            case["saved_cost"]
            +
            case["avoided_loss"]
            +
            case["revenue_gain"]
        )

        total_effect += effect
        total_investment += case["investment"]

        opportunities.append({

            "case":
                case["name"],

            "economic_effect":
                effect,

            "recommendation":
                "IMPLEMENT"
        })


    roi = 0

    if total_investment:

        roi = round(
            (
                (total_effect - total_investment)
                /
                total_investment
            )
            * 100,
            2
        )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "ROI Intelligence Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "cases":
            len(cases),

        "economic_effect":
            total_effect,

        "investment":
            total_investment,

        "roi_percent":
            roi,

        "opportunities":
            opportunities
    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze(),
            ensure_ascii=False,
            indent=2
        )
    )
