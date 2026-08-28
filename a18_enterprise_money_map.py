#!/usr/bin/env python3

"""
A18 Enterprise Money Map V1.0

Maps enterprise value zones.

Shows:
- money leaks
- improvement areas
- priorities
- executive focus

OPERATIONAL
"""

import json
from datetime import datetime


def build_map():

    zones = []

    # Money leaks
    try:
        import a18_money_leak_engine as leak

        data = leak.detect()

        for item in data.get("leaks", []):

            value = item.get(
                "possible_loss"
            )

            score = 10

            if isinstance(value, (int, float)):
                score += 50

            zones.append({

                "zone":
                    item.get("area"),

                "problem":
                    item.get("problem"),

                "economic_signal":
                    value,

                "priority_score":
                    score,

                "recommended_action":
                    item.get("action")

            })

    except Exception:
        pass


    # ROI opportunities

    try:
        import a18_roi_intelligence as roi

        data = roi.analyze()

        for item in data.get("opportunities", []):

            effect = item.get(
                "economic_effect"
            )

            zones.append({

                "zone":
                    "ROI_OPPORTUNITY",

                "problem":
                    item.get("case"),

                "economic_signal":
                    effect,

                "priority_score":
                    80,

                "recommended_action":
                    "IMPLEMENT"

            })

    except Exception:
        pass


    zones = sorted(
        zones,
        key=lambda x:
            x.get(
                "priority_score",
                0
            ),
        reverse=True
    )


    measurable = sum(
        x["economic_signal"]
        for x in zones
        if isinstance(
            x["economic_signal"],
            (int,float)
        )
    )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Enterprise Money Map V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "zones_detected":
            len(zones),

        "measurable_value":
            measurable,

        "executive_message":
            "ATTACK_HIGHEST_VALUE_ZONE_FIRST",

        "money_zones":
            zones

    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_map(),
            ensure_ascii=False,
            indent=2
        )
    )
