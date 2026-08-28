#!/usr/bin/env python3

"""
A18 TCHE-20 Asset Governance Report V1.0

Executive asset condition summary.

Combines:
- Asset Performance
- Asset Risk Assessment
- Operational Monitor

Does NOT manage.
Does NOT allocate capital.

OPERATIONAL
"""

import json
from datetime import datetime


def build_report():

    performance = {}
    risk = {}
    operations = {}


    try:
        import a18_tche20_asset_performance_v2 as perf
        performance = perf.analyze_assets()

    except Exception as e:
        performance = {
            "error": str(e)
        }


    try:
        import a18_tche20_asset_risk_assessment as risk_module
        risk = risk_module.assess()

    except Exception as e:
        risk = {
            "error": str(e)
        }


    try:
        import a18_tche20_operational_monitor as monitor
        operations = monitor.monitor()

    except Exception as e:
        operations = {
            "error": str(e)
        }


    risk_level = risk.get(
        "risk_level",
        "UNKNOWN"
    )


    if risk_level == "LOW":

        asset_condition = "STABLE"

    elif risk_level == "MEDIUM":

        asset_condition = "REVIEW"

    else:

        asset_condition = "ATTENTION"


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Asset Governance Report V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "unit":
            "ТЧЭ-20",

        "purpose":
            "ASSET_STATE_VISIBILITY",

        "asset_condition":
            asset_condition,

        "operational_state":
            operations.get(
                "status",
                "UNKNOWN"
            ),

        "risk_level":
            risk_level,

        "risk_score":
            risk.get(
                "risk_score",
                0
            ),

        "management_attention":
            "REQUIRED"
            if risk_level != "LOW"
            else
            "NONE",

        "summary":
            {
                "performance":
                    performance,

                "risk_assessment":
                    risk,

                "operations":
                    operations
            },

        "message":
            "ASSET_CONDITION_READY_FOR_EXECUTIVE_REVIEW"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
