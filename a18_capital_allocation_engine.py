#!/usr/bin/env python3

"""
A18 Capital Allocation Engine V1.0

Investment decision intelligence.

Answers:
Where should capital be allocated
for maximum enterprise value.

OPERATIONAL
"""

import json
from datetime import datetime


def allocate():

    options = []

    try:
        import a18_value_discovery_engine as discovery

        data = discovery.discover()

        for item in data.get("opportunities", []):

            options.append({

                "area":
                    item["area"],

                "initiative":
                    item["problem"],

                "expected_value":
                    item["value"],

                "priority":
                    item["priority"],

                "decision":
                    "CONSIDER_INVESTMENT"

            })


    except Exception as e:

        return {
            "error": str(e)
        }


    numeric = [
        x for x in options
        if isinstance(
            x["expected_value"],
            (int, float)
        )
    ]


    best = None

    if numeric:

        best = max(
            numeric,
            key=lambda x:
                x["expected_value"]
        )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Capital Allocation Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "investment_options":
            len(options),

        "recommended_direction":
            best,

        "executive_message":
            "ALLOCATE_CAPITAL_TO_HIGHEST_VALUE"
            if best
            else
            "NEED_MORE_DATA",

        "options":
            options

    }


if __name__ == "__main__":

    print(
        json.dumps(
            allocate(),
            ensure_ascii=False,
            indent=2
        )
    )
