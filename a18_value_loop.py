#!/usr/bin/env python3

"""
A18 Value Loop V1.0

Enterprise value decision cycle.

Problem ->
Financial impact ->
Action ->
Owner ->
Expected result

OPERATIONAL
"""

import json
from datetime import datetime


def safe(module, func):
    try:
        m = __import__(module)
        return getattr(m, func)()
    except Exception:
        return {}


def build_value_loop():

    roi = safe(
        "a18_roi_intelligence",
        "analyze"
    )

    supply = safe(
        "a18_supply_intelligence_core",
        "analyze"
    )

    actions = []

    # Financial opportunities

    for item in roi.get("opportunities", []):

        actions.append({

            "source": "FINANCE",

            "problem":
                item.get("case"),

            "economic_effect":
                item.get("economic_effect"),

            "action":
                "IMPLEMENT_OPTIMIZATION",

            "owner":
                "EXECUTIVE_MANAGER"
        })


    # Supply risks

    if supply.get("high_risk", 0) > 0:

        actions.append({

            "source": "SUPPLY",

            "problem":
                "Supplier dependency risk",

            "economic_effect":
                "AVOID_LOSS",

            "action":
                "CREATE_ALTERNATIVE_SUPPLY_CHAIN",

            "owner":
                "PROCUREMENT_MANAGER"
        })


    total_value = 0

    for item in actions:

        if isinstance(
            item.get("economic_effect"),
            (int,float)
        ):
            total_value += item["economic_effect"]


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Value Loop V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "value_points":
            len(actions),

        "potential_value":
            total_value,

        "actions":
            actions,

        "executive_message":
            "FOCUS_ON_HIGH_VALUE_ACTIONS"
            if actions
            else "NO_ACTION_REQUIRED"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_value_loop(),
            ensure_ascii=False,
            indent=2
        )
    )
