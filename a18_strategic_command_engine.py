#!/usr/bin/env python3

"""
A18 Strategic Command Engine V1.0

Executive intelligence layer.

Transforms enterprise signals
into strategic capital decisions.

Modes:
- OWNER
- BANK
- MINISTRY
- ENTERPRISE

OPERATIONAL
"""

import json
from datetime import datetime


def collect_signals():

    signals = []

    try:
        import a18_value_discovery_engine as discovery

        data = discovery.discover()

        for item in data.get("opportunities", []):

            signals.append(item)

    except Exception:
        pass


    return signals


def build_strategy(mode="OWNER"):

    signals = collect_signals()

    critical = [
        x for x in signals
        if x.get("priority") == "CRITICAL"
    ]

    high = [
        x for x in signals
        if x.get("priority") == "HIGH"
    ]


    if critical:

        main_problem = critical[0]["problem"]
        priority = "CRITICAL"

    elif high:

        main_problem = high[0]["problem"]
        priority = "HIGH"

    else:

        main_problem = "NO_MAJOR_SIGNAL"
        priority = "NORMAL"


    if mode == "OWNER":

        strategy = {
            "goal": "INCREASE_ENTERPRISE_VALUE",
            "decision":
                "INVEST_IN_HIGH_RETURN_ACTIONS",
            "focus":
                "PROFIT_AND_GROWTH"
        }


    elif mode == "BANK":

        strategy = {
            "goal": "REDUCE_CREDIT_RISK",
            "decision":
                "FINANCE_CONTROLLED_GROWTH",
            "focus":
                "STABILITY_AND_TRANSPARENCY"
        }


    elif mode == "MINISTRY":

        strategy = {
            "goal": "IMPROVE_REGIONAL_EFFICIENCY",
            "decision":
                "DIRECT_RESOURCES_TO_HIGH_IMPACT_AREAS",
            "focus":
                "INDUSTRIAL_DEVELOPMENT"
        }


    else:

        strategy = {
            "goal": "OPTIMIZE_OPERATIONS",
            "decision":
                "EXECUTE_PRIORITY_ACTIONS",
            "focus":
                "ENTERPRISE_MANAGEMENT"
        }


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Strategic Command Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "stakeholder":
            mode,

        "signal_count":
            len(signals),

        "priority":
            priority,

        "main_problem":
            main_problem,

        "strategy":
            strategy,

        "executive_message":
            "CAPITAL_MUST_FOLLOW_VALUE"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_strategy(),
            ensure_ascii=False,
            indent=2
        )
    )
