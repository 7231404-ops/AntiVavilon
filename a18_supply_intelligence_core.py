#!/usr/bin/env python3

"""
A18 Supply Intelligence Core V1.0

Universal supply chain intelligence layer.

Tracks:
- suppliers
- imported goods
- logistics
- risks
- executive recommendations

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DB = (
    ROOT /
    "data" /
    "a18_supply_intelligence.json"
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


def add_supply_item(
    product,
    supplier,
    country,
    cost,
    delivery_days,
    risk
):

    items = load()

    item = {

        "id":
            len(items) + 1,

        "product":
            product,

        "supplier":
            supplier,

        "country":
            country,

        "cost":
            cost,

        "delivery_days":
            delivery_days,

        "risk":
            risk,

        "created":
            datetime.now().isoformat()
    }

    items.append(item)

    save(items)

    return item



def analyze():

    items = load()

    high_risk = []

    for item in items:

        if item.get("risk") in [
            "HIGH",
            "CRITICAL"
        ]:
            high_risk.append(item)


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Supply Intelligence Core V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "supplies":
            len(items),

        "high_risk":
            len(high_risk),

        "recommendation":
            "REVIEW_SUPPLIERS"
            if high_risk
            else "NORMAL"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze(),
            ensure_ascii=False,
            indent=2
        )
    )
