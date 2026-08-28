#!/usr/bin/env python3

"""
A18 Investment Board V1.0

Capital allocation decision layer.

Evaluates:
- value
- risk
- strategic importance
- stakeholder perspective

OPERATIONAL
"""

import json
from datetime import datetime


def evaluate(mode="OWNER"):

    decisions = []

    try:
        import a18_value_discovery_engine as discovery

        data = discovery.discover()

        for item in data.get("opportunities", []):

            score = 0

            if item.get("priority") == "CRITICAL":
                score += 50

            if item.get("priority") == "HIGH":
                score += 30

            if item.get("area") == "FINANCE":
                score += 20

            if item.get("area") == "SUPPLY_CHAIN":
                score += 25


            decision = "REVIEW"

            if score >= 50:
                decision = "INVEST_NOW"

            elif score >= 30:
                decision = "PILOT"


            decisions.append({

                "initiative":
                    item.get("problem"),

                "area":
                    item.get("area"),

                "priority":
                    item.get("priority"),

                "investment_score":
                    score,

                "decision":
                    decision,

                "control_required":
                    True

            })


    except Exception as e:

        return {
            "error": str(e)
        }


    best = None

    if decisions:

        best = max(
            decisions,
            key=lambda x:
            x["investment_score"]
        )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Investment Board V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "stakeholder":
            mode,

        "projects_reviewed":
            len(decisions),

        "recommended_investment":
            best,

        "decisions":
            decisions
    }


if __name__ == "__main__":

    print(
        json.dumps(
            evaluate(),
            ensure_ascii=False,
            indent=2
        )
    )
