#!/usr/bin/env python3

"""
A18 KTJ V1.5 Intelligence Report

Aggregation layer:
Trend + Forecast + KPI

READ_ONLY
"""

import json
from datetime import datetime

import a18_ktj_v15_trend_engine
import a18_ktj_v15_forecast_engine
import a18_ktj_v14_kpi_engine


def build_priority(trend, forecast, kpi):

    if kpi["priority"] == "CRITICAL":
        return "CRITICAL"

    if forecast["forecast"] == "RISK_INCREASE_EXPECTED":
        return "HIGH"

    if trend["direction"] == "WORSENING":
        return "HIGH"

    return kpi["priority"]


def build_report():

    trend = (
        a18_ktj_v15_trend_engine
        .calculate_trend()
    )

    forecast = (
        a18_ktj_v15_forecast_engine
        .forecast()
    )

    kpi = (
        a18_ktj_v14_kpi_engine
        .build_kpi()
    )

    priority = build_priority(
        trend,
        forecast,
        kpi
    )

    return {
        "system": "A18.SYSTEMS",

        "module":
            "KTJ V1.5 Intelligence Report",

        "time":
            datetime.now().isoformat(),

        "mode":
            "READ_ONLY",

        "intelligence": {

            "trend":
                trend,

            "forecast":
                forecast,

            "kpi":
                kpi
        },

        "executive": {

            "priority":
                priority,

            "action":
                "EXECUTIVE_REVIEW",

            "status":
                "READY"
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
