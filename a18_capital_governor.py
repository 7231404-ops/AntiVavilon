#!/usr/bin/env python3

"""
A18 Capital Governor V1.0

Controls capital allocation decisions.

Decision Board -> Capital Control -> Action

Rules:
- APPROVE strong value
- PILOT test value
- REVIEW unknown risk
- BLOCK weak signals

OPERATIONAL
"""

import json
from datetime import datetime


def govern():

    decisions = []

    try:
        import a18_executive_decision_board as board

        data = board.create_board()

        for item in data.get("board", []):

            value = item.get(
                "value_signal"
            )

            priority = item.get(
                "priority",
                0
            )

            capital_action = "REVIEW_CAPITAL"


            if isinstance(value, (int, float)):

                if value >= 5000 and priority >= 70:
                    capital_action = "RELEASE_CAPITAL"

                elif value >= 1000:
                    capital_action = "PILOT_CAPITAL"


            else:

                capital_action = "REQUEST_ANALYSIS"


            decisions.append({

                "initiative":
                    item.get("initiative"),

                "area":
                    item.get("area"),

                "value_signal":
                    value,

                "priority":
                    priority,

                "board_decision":
                    item.get("decision"),

                "capital_decision":
                    capital_action,

                "owner":
                    item.get("owner"),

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
            "Capital Governor V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "projects_checked":
            len(decisions),

        "capital_actions":
            {
                "RELEASE_CAPITAL":
                    sum(
                        1 for x in decisions
                        if x["capital_decision"] == "RELEASE_CAPITAL"
                    ),

                "PILOT_CAPITAL":
                    sum(
                        1 for x in decisions
                        if x["capital_decision"] == "PILOT_CAPITAL"
                    ),

                "REQUEST_ANALYSIS":
                    sum(
                        1 for x in decisions
                        if x["capital_decision"] == "REQUEST_ANALYSIS"
                    )
            },

        "decisions":
            decisions
    }


if __name__ == "__main__":

    print(
        json.dumps(
            govern(),
            ensure_ascii=False,
            indent=2
        )
    )
