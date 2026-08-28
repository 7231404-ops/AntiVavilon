#!/usr/bin/env python3

"""
A18 TCHE-20 Executive Bridge V1.0

Connects:
Identity -> Value Radar -> Executive Decision

Output:
- enterprise status
- priorities
- recommended actions

OPERATIONAL
"""

import json
from datetime import datetime


def build_bridge():

    signals = []

    try:
        import a18_tche20_identity_layer as identity
        unit = identity.identity()

    except Exception as e:
        unit = {
            "error": str(e)
        }

    try:
        import a18_depot_value_radar_v2 as radar

        value_data = radar.radar()

        alerts = value_data.get(
            "alerts",
            []
        )

        for item in alerts:

            signals.append({

                "area":
                    item.get("area"),

                "finding":
                    item.get("finding"),

                "risk":
                    item.get("risk"),

                "action":
                    item.get("action")
            })

    except Exception as e:

        signals.append({

            "area":
                "SYSTEM",

            "finding":
                str(e),

            "risk":
                "UNKNOWN",

            "action":
                "CHECK_MODULE"
        })


    if signals:

        executive_status = "ACTION_REQUIRED"

    else:

        executive_status = "STABLE_MONITORING"


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Executive Bridge V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "enterprise_unit":
            unit.get(
                "enterprise_unit"
            ),

        "executive_status":
            executive_status,

        "signals_count":
            len(signals),

        "priority_question":
            "WHERE_IS_THE_NEXT_VALUE_OR_RISK?",

        "recommended_actions":
            signals,

        "message":
            "MANAGEMENT_SIGNAL_READY"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_bridge(),
            ensure_ascii=False,
            indent=2
        )
    )
