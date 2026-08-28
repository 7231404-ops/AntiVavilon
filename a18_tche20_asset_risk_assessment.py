#!/usr/bin/env python3

"""
A18 TCHE-20 Asset Risk Assessment V1.0

Evaluates asset value preservation risk.

Analyzes:
- utilization activity
- fuel efficiency
- operational signals

Does NOT manage assets.
Does NOT allocate capital.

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


def assess():

    risks = []
    score = 0


    # Activity check

    trips = query("""
        SELECT COUNT(*)
        FROM travel_orders
    """)

    trip_count = 0

    if trips:
        trip_count = trips[0][0]


    if trip_count == 0:

        risks.append({

            "area":
                "UTILIZATION",

            "risk":
                "NO_OPERATIONAL_ACTIVITY",

            "severity":
                "MEDIUM",

            "impact":
                "ASSET_IDLE_RISK"

        })

        score += 20


    # Fuel efficiency check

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


        if efficiency < 95:

            risks.append({

                "area":
                    "FUEL",

                "risk":
                    "EFFICIENCY_LOSS",

                "metric":
                    efficiency,

                "severity":
                    "HIGH",

                "impact":
                    "VALUE_DECREASE"

            })

            score += 40


    # Operational events

    events = query("""
        SELECT COUNT(*)
        FROM event_log
    """)


    event_count = 0

    if events:
        event_count = events[0][0]


    if event_count == 0:

        risks.append({

            "area":
                "CONTROL",

            "risk":
                "NO_OPERATIONAL_HISTORY",

            "severity":
                "LOW",

            "impact":
                "LOW_VISIBILITY"

        })

        score += 10


    if score >= 50:
        level = "HIGH"

    elif score >= 20:
        level = "MEDIUM"

    else:
        level = "LOW"


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Asset Risk Assessment V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "unit":
            "ТЧЭ-20",

        "role":
            "ASSET_RISK_MONITOR",

        "risk_score":
            score,

        "risk_level":
            level,

        "asset_value_status":
            "PROTECTED"
            if level == "LOW"
            else
            "REVIEW_REQUIRED",

        "risks":
            risks,

        "message":
            "ASSET_VALUE_PRESERVATION_MONITORED"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            assess(),
            ensure_ascii=False,
            indent=2
        )
    )
