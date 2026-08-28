#!/usr/bin/env python3

"""
A18 Value Engine V1.0

Converts enterprise problems
into business value priorities.

OPERATIONAL
"""

import json
from datetime import datetime


def evaluate():

    opportunities = []

    try:
        import a18_roi_intelligence as roi

        data = roi.analyze()

        for item in data.get("opportunities", []):

            opportunities.append({
                "source": "ROI",
                "name": item["case"],
                "effect": item["economic_effect"],
                "priority": "HIGH"
            })

    except Exception:
        pass


    try:
        import a18_supply_intelligence_core as supply

        data = supply.analyze()

        if data.get("high_risk", 0) > 0:

            opportunities.append({
                "source": "SUPPLY",
                "name": "Risk reduction through alternative suppliers",
                "effect": "AVOID_LOSS",
                "priority": "HIGH"
            })

    except Exception:
        pass


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Value Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "value_opportunities":
            len(opportunities),

        "opportunities":
            opportunities,

        "executive_message":
            "FOCUS_ON_HIGH_VALUE_ACTIONS"
            if opportunities
            else "NO_ACTION_REQUIRED"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            evaluate(),
            ensure_ascii=False,
            indent=2
        )
    )
