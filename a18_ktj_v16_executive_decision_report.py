#!/usr/bin/env python3

"""
A18 KTJ V1.6 Executive Decision Report

Aggregation:
KPI + Intelligence + Decision

READ_ONLY
"""

import json
from datetime import datetime

import a18_ktj_v15_intelligence_report
import a18_ktj_v16_decision_engine


def build_report():

    intelligence = (
        a18_ktj_v15_intelligence_report
        .build_report()
    )

    kpi = intelligence["intelligence"]["kpi"]
    forecast = intelligence["intelligence"]["forecast"]

    decision = (
        a18_ktj_v16_decision_engine
        .make_decision(
            priority=kpi["priority"],
            forecast=forecast["forecast"],
            deviation_pct=kpi["deviation_pct"]
        )
    )

    return {

        "system": "A18.SYSTEMS",

        "module":
            "KTJ V1.6 Executive Decision Report",

        "time":
            datetime.now().isoformat(),

        "mode":
            "READ_ONLY",

        "signals": {

            "priority":
                kpi["priority"],

            "risk_count":
                kpi["risk_count"],

            "deviation_pct":
                kpi["deviation_pct"],

            "forecast":
                forecast["forecast"]
        },

        "decision":
            decision,

        "status":
            "READY"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
