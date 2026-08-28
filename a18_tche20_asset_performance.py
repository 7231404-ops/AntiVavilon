#!/usr/bin/env python3

"""
A18 TCHE-20 Asset Performance Intelligence V1.0

Asset utilization monitoring.

Analyzes:
- locomotives
- fuel efficiency
- operational activity
- maintenance signals

Does NOT manage assets.
Provides operational intelligence.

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

    signals = []


    # Locomotive operations

    locomotives = query("""
        SELECT COUNT(*)
        FROM travel_orders
    """)

    trips = 0

    if locomotives:
        trips = locomotives[0][0]


    if trips > 0:

        signals.append({

            "asset_area":
                "LOCOMOTIVES",

            "signal":
                "Operational activity registered",

            "metric":
                trips,

            "status":
                "ACTIVE"

        })


    # Fuel efficiency

    fuel = query("""
        SELECT
            SUM(norm_liters),
            SUM(fact_liters)
        FROM fuel_writeoffs
    """)


    fuel_status = "NO_DATA"


    if fuel and fuel[0][0]:

        norm = fuel[0][0]
        fact = fuel[0][1]

        efficiency = round(
            (norm / fact) * 100,
            2
        )

        fuel_status = efficiency


        if efficiency < 95:

            signals.append({

                "asset_area":
                    "FUEL_EFFICIENCY",

                "signal":
                    "Efficiency decrease",

                "metric":
                    efficiency,

                "status":
                    "REVIEW_REQUIRED"

            })


    # Maintenance events

    events = query("""
        SELECT COUNT(*)
        FROM event_log
    """)

    event_count = 0

    if events:
        event_count = events[0][0]


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Asset Performance Intelligence V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "unit":
            "ТЧЭ-20",

        "role":
            "ASSET_UTILIZATION_MONITOR",

        "assets_checked":
            [
                "LOCOMOTIVES",
                "FUEL",
                "OPERATIONS"
            ],

        "operational_activity":
            trips,

        "event_records":
            event_count,

        "signals":
            signals,

        "status":
            "NORMAL"
            if not signals
            else
            "ATTENTION_REQUIRED",

        "message":
            "ASSET_VALUE_DEPENDS_ON_OPERATIONAL_EFFICIENCY"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze_assets(),
            ensure_ascii=False,
            indent=2
        )
    )
