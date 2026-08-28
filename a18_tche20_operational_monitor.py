#!/usr/bin/env python3

"""
A18 TCHE-20 Operational Monitor V1.0

Operational execution intelligence.

Role:
- collect operational signals
- detect deviations
- prepare escalation

Does NOT make capital decisions.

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


def monitor():

    deviations = []


    # Fuel control
    fuel = query("""
        SELECT
            SUM(norm_liters),
            SUM(fact_liters),
            SUM(deviation)
        FROM fuel_writeoffs
    """)

    if fuel and fuel[0][0]:

        norm = fuel[0][0]
        fact = fuel[0][1]
        deviation = fuel[0][2]

        deviation_pct = 0

        if norm:
            deviation_pct = round(
                ((fact - norm) / norm) * 100,
                2
            )

        if abs(deviation_pct) > 5:

            deviations.append({

                "area": "FUEL",

                "finding":
                    "Расход топлива выше нормы",

                "metric":
                    deviation_pct,

                "severity":
                    "HIGH",

                "escalation":
                    "REPORT_TO_MANAGEMENT"

            })


    # GSM stock

    gsm = query("""
        SELECT
            COUNT(*),
            SUM(volume_liters)
        FROM gsm_inventory
    """)


    if gsm and gsm[0][1]:

        deviations.append({

            "area":
                "GSM",

            "finding":
                "Топливные запасы требуют контроля",

            "metric":
                gsm[0][1],

            "severity":
                "MEDIUM",

            "escalation":
                "OPERATIONAL_REVIEW"

        })


    # Operational events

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
            "TCHE-20 Operational Monitor V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "unit":
            "ТЧЭ-20",

        "role":
            "EXECUTION_MONITOR",

        "deviations":
            len(deviations),

        "operational_events":
            event_count,

        "status":
            "NORMAL"
            if not deviations
            else
            "DEVIATION_DETECTED",

        "signals":
            deviations,

        "message":
            "OPERATIONAL_FACTS_READY_FOR_MANAGEMENT"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            monitor(),
            ensure_ascii=False,
            indent=2
        )
    )
