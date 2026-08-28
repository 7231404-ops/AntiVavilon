#!/usr/bin/env python3

"""
A18 Learning Loop V1.0

Enterprise decision learning layer.

Analyzes:
- completed actions
- results
- efficiency signals

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DB = (
    ROOT /
    "data" /
    "a18_action_memory.json"
)


def load():

    if not DB.exists():
        return []

    return json.loads(
        DB.read_text(
            encoding="utf-8"
        )
    )


def analyze_learning():

    actions = load()

    completed = []
    active = []

    for item in actions:

        if item.get("status") == "COMPLETED":
            completed.append(item)

        else:
            active.append(item)


    success_rate = 0

    if completed:

        success_rate = round(
            (
                len(
                    [
                        x for x in completed
                        if x.get("result")
                    ]
                )
                /
                len(completed)
            ) * 100,
            2
        )


    recommendations = []


    for item in active:

        recommendations.append({

            "area":
                item.get("area"),

            "lesson":
                "Ожидается результат решения",

            "action":
                item.get("action")

        })


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Learning Loop V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "knowledge": {

            "total_actions":
                len(actions),

            "completed":
                len(completed),

            "success_rate":
                success_rate
        },

        "recommendations":
            recommendations
    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze_learning(),
            ensure_ascii=False,
            indent=2
        )
    )
