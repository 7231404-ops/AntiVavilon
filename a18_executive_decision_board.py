#!/usr/bin/env python3

"""
A18 Executive Decision Board V1.0

Decision approval layer.

Advisor -> Decision -> Action

OPERATIONAL
"""

import json
from datetime import datetime


def create_board():

    decisions = []

    try:
        import a18_executive_advisor as advisor

        data = advisor.advise()

        for idx, item in enumerate(
            data.get("recommendations", []),
            start=1
        ):

            priority = item.get(
                "priority",
                0
            )

            decision = "REVIEW"

            if priority >= 70:
                decision = "APPROVE"

            elif priority >= 30:
                decision = "PILOT"


            owner = "EXECUTIVE_MANAGER"

            if item.get("area") == "PROCUREMENT":
                owner = "PROCUREMENT_MANAGER"

            elif item.get("area") == "SUPPLY_CHAIN":
                owner = "SUPPLY_MANAGER"


            decisions.append({

                "id":
                    idx,

                "initiative":
                    item.get("problem"),

                "area":
                    item.get("area"),

                "value_signal":
                    item.get("value_signal"),

                "priority":
                    priority,

                "decision":
                    decision,

                "owner":
                    owner,

                "status":
                    "PENDING_EXECUTION",

                "created":
                    datetime.now().isoformat()
            })


    except Exception as e:

        return {
            "error": str(e)
        }


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Executive Decision Board V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "decisions":
            len(decisions),

        "approved":
            sum(
                1
                for x in decisions
                if x["decision"] == "APPROVE"
            ),

        "board":
            decisions
    }


if __name__ == "__main__":

    print(
        json.dumps(
            create_board(),
            ensure_ascii=False,
            indent=2
        )
    )
