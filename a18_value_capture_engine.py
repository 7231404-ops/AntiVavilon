#!/usr/bin/env python3

"""
A18 Value Capture Engine V1.0

Converts discovered opportunities
into controlled business initiatives.

OPERATIONAL
"""

import json
from datetime import datetime


def capture():

    initiatives = []

    try:
        import a18_value_discovery_engine as discovery

        data = discovery.discover()

        for index, item in enumerate(
            data.get("opportunities", []),
            start=1
        ):

            owner = "EXECUTIVE_MANAGER"

            if item["area"] == "SUPPLY_CHAIN":
                owner = "PROCUREMENT_MANAGER"

            elif item["area"] == "FINANCE":
                owner = "FINANCE_MANAGER"

            elif item["area"] == "MANAGEMENT":
                owner = "GENERAL_MANAGER"


            initiatives.append({

                "id":
                    index,

                "area":
                    item["area"],

                "problem":
                    item["problem"],

                "expected_value":
                    item["value"],

                "priority":
                    item["priority"],

                "action":
                    item["action"],

                "owner":
                    owner,

                "status":
                    "CREATED",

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
            "Value Capture Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "initiatives":
            len(initiatives),

        "capture_status":
            "READY",

        "items":
            initiatives
    }


if __name__ == "__main__":

    print(
        json.dumps(
            capture(),
            ensure_ascii=False,
            indent=2
        )
    )
