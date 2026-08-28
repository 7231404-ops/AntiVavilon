#!/usr/bin/env python3

"""
A18 TCHE-20 Asset Performance Intelligence V2.0

Operational asset intelligence.

Separates:
- operational activity
- risk signals

Does NOT manage assets.
Only reports asset utilization quality.

OPERATIONAL
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime


DB = Path("data/mustang_depot.db")


def query(sql):
    try:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute(sql)
        data = cur.fetchall()
        conn.close()
        return data
    except Exception:
        return []


def analyze_assets():

    operational = []
    risks = []


    # Locomotive activity

    trips = query("""
        SELECT COUNT(*)
        FROM travel_orders
    """)

    trip_count = 0

    if trips:
        trip_count = trips[0][0]


    operational.append({

        "area":
            "LOCOMOTIVES",

        "signal":
            "Operational activity",

        "metric":
            trip_count,

        "severity":
            "INFO"

    })


    # Fuel efficiency

    fuel = query("""
        SELECT
            SUM(norm_liters),
            SUM(fact_liters)
        FROM fuel_writeoffs
    """)


    if fuel and fuel[0][0]:

        norm = fuel[0][0]
        fact = fuel[0][1]

        efficiency = round(
            (norm / fact) * 100,
            2
        )

        operational.append({

            "area":
                "FUEL",

            "signal":
                "Fuel efficiency",

            "metric":
                efficiency,

            "severity":
                "INFO"

        })


        if efficiency < 95:

            risks.append({

                "area":
                    "FUEL",

                "signal":
                    "Efficiency below threshold",

                "metric":
                    efficiency,

                "severity":
                    "HIGH",

                "action":
                    "OPERATIONAL_REVIEW"

            })


    # Events

    events = query("""
        SELECT COUNT(*)
        FROM event_log
    """)

    event_count = 0

    if events:
        event_count = events[0][0]


    operational.append({

        "area":
            "CONTROL",

        "signal":
            "Registered events",

        "metric":
            event_count,

        "severity":
            "INFO"

    })


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Asset Performance Intelligence V2.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "unit":
            "ТЧЭ-20",

        "role":
            "ASSET_UTILIZATION_MONITOR",

        "operational_signals":
            operational,

        "risk_signals":
            risks,

        "risk_count":
            len(risks),

        "status":
            "ATTENTION_REQUIRED"
            if risks
            else
            "NORMAL",

        "message":
            "ASSET_VALUE_MONITORED_WITHOUT_MANAGEMENT_OVERRIDE"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze_assets(),
            ensure_ascii=False,
            indent=2
        )
    )
