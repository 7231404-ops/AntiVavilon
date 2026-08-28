#!/usr/bin/env python3

"""
A18 Executive Advisor V1.0

Turns enterprise signals into executive recommendations.

Views:
- OWNER
- BANK
- MINISTRY
- ENTERPRISE

OPERATIONAL
"""

import json
from datetime import datetime


def advise(view="OWNER"):

    recommendations = []

    try:
        import a18_enterprise_money_map as money

        data = money.build_map()

        zones = data.get(
            "money_zones",
            []
        )

        for zone in zones[:3]:

            recommendations.append({

                "area":
                    zone.get("zone"),

                "problem":
                    zone.get("problem"),

                "value_signal":
                    zone.get("economic_signal"),

                "priority":
                    zone.get("priority_score"),

                "action":
                    zone.get("recommended_action")

            })

    except Exception as e:

        return {
            "error": str(e)
        }


    if view == "OWNER":

        message = {
            "goal":
                "INCREASE_ENTERPRISE_VALUE",

            "decision":
                "INVEST_IN_HIGH_RETURN_AREAS",

            "focus":
                "PROFIT_GROWTH"
        }


    elif view == "BANK":

        message = {

            "goal":
                "REDUCE_FINANCING_RISK",

            "decision":
                "FINANCE_TRANSPARENT_OPERATIONS",

            "focus":
                "STABILITY"
        }


    elif view == "MINISTRY":

        message = {

            "goal":
                "IMPROVE_INDUSTRY_EFFICIENCY",

            "decision":
                "DIRECT_RESOURCES_TO_EFFECTIVE_ZONES",

            "focus":
                "REGIONAL_DEVELOPMENT"
        }


    else:

        message = {

            "goal":
                "EXECUTE_PRIORITY_ACTIONS",

            "decision":
                "CONTROL_OPERATIONS",

            "focus":
                "MANAGEMENT"
        }


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Executive Advisor V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "stakeholder":
            view,

        "executive_question":
            "WHERE_IS_THE_NEXT_VALUE?",

        "strategy":
            message,

        "recommendations":
            recommendations,

        "status":
            "READY_FOR_DECISION"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            advise(),
            ensure_ascii=False,
            indent=2
        )
    )
