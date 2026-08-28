#!/usr/bin/env python3

"""
A18 Financial Intelligence Core V1.0

Enterprise money intelligence layer.

Analyzes:
- purchase cost
- supplier alternatives
- risk cost
- savings opportunities

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DB = (
    ROOT /
    "data" /
    "a18_financial_intelligence.json"
)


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
    current_cost,
    alternative_cost,
    risk_loss
):

    items = load()

    item = {

        "id":
            len(items) + 1,

        "name":
            name,

        "current_cost":
            current_cost,

        "alternative_cost":
            alternative_cost,

        "price_difference":
            alternative_cost - current_cost,

        "risk_loss":
            risk_loss,

        "created":
            datetime.now().isoformat()
    }

    items.append(item)

    save(items)

    return item


def analyze():

    items = load()

    opportunities = []

    total_savings = 0


    for item in items:

        saving = (
            item["risk_loss"]
            -
            abs(item["price_difference"])
        )

        if saving > 0:

            opportunities.append({

                "case":
                    item["name"],

                "potential_effect":
                    saving,

                "recommendation":
                    "OPTIMIZE_DECISION"

            })

            total_savings += saving


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Financial Intelligence Core V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "cases":
            len(items),

        "potential_effect":
            total_savings,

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
