#!/usr/bin/env python3

"""
A18 KTJ V1.4 Executive Report

Aggregation layer:
Health + KPI + Executive Decision

READ_ONLY
"""

import json
from datetime import datetime

import a18_ktj_v14_health_check
import a18_ktj_v14_kpi_engine


def build_decision(kpi):

    if kpi["priority"] == "CRITICAL":
        return "ESCALATE"

    if kpi["priority"] == "HIGH":
        return "INVESTIGATE"

    return "MONITOR"


def build_report():

    health = (
        a18_ktj_v14_health_check
        .build_health_report()
    )

    kpi = (
        a18_ktj_v14_kpi_engine
        .build_kpi()
    )

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ Executive Report",

        "version":
            "V1.4",

        "generated":
            datetime.now().isoformat(),

        "mode":
            "READ_ONLY",

        "health":
            health,

        "kpi":
            kpi,

        "decision":
            {
                "state":
                    build_decision(kpi),

                "priority":
                    kpi["priority"],

                "action":
                    "EXECUTIVE_REVIEW"
            }
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
