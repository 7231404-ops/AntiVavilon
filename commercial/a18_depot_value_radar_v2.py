#!/usr/bin/env python3

"""
A18 Depot Value Radar V2.0

Operational value intelligence.

Analyzes:
- Fuel deviation %
- GSM stock concentration
- Financial risk
- Operational activity

Output:
- value score
- risk zones
- executive actions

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


def radar():

    alerts = []
    value_score = 0


    # FUEL CONTROL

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

            alerts.append({

                "area":
                    "FUEL",

                "finding":
                    "Fuel deviation above threshold",

                "metric":
                    deviation_pct,

                "risk":
                    "HIGH",

                "action":
                    "AUDIT_FUEL_USAGE"

            })

            value_score += 40


        else:

            value_score += 10



    # GSM INVENTORY

    inventory = query("""
        SELECT
            SUM(volume_liters),
            COUNT(*)
        FROM gsm_inventory
    """)


    if inventory and inventory[0][0]:

        liters = inventory[0][0]
        items = inventory[0][1]


        alerts.append({

            "area":
                "GSM",

            "finding":
                "Fuel stock monitored",

            "metric":
                liters,

            "records":
                items,

            "risk":
                "MEDIUM",

            "action":
                "OPTIMIZE_STOCK_TURNOVER"

        })


        value_score += 20



    # FINANCE RISK

    finance = query("""
        SELECT
            COUNT(*)
        FROM fuel_finance
        WHERE risk_level IN ('HIGH','CRITICAL')
    """)


    high_risk = 0

    if finance and finance[0][0]:
        high_risk = finance[0][0]


    if high_risk > 0:

        alerts.append({

            "area":
                "FINANCE",

            "finding":
                "High financial risk",

            "metric":
                high_risk,

            "risk":
                "HIGH",

            "action":
                "EXECUTIVE_REVIEW"

        })

        value_score += 30



    # CONTROL

    events = query("""
        SELECT COUNT(*)
        FROM event_log
    """)


    if events and events[0][0]:

        value_score += 5


    if value_score >= 60:
        priority = "IMMEDIATE_ACTION"

    elif value_score >= 30:
        priority = "CONTROL_REQUIRED"

    else:
        priority = "MONITOR"



    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Depot Value Radar V2.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "depot":
            "ТЧ-20",

        "value_score":
            value_score,

        "executive_priority":
            priority,

        "alerts_detected":
            len(alerts),

        "alerts":
            alerts,

        "message":
            "CONNECT_OPERATIONAL_DATA_TO_CAPITAL_DECISIONS"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            radar(),
            ensure_ascii=False,
            indent=2
        )
    )
