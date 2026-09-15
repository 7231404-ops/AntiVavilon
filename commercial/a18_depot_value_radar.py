#!/usr/bin/env python3

"""
A18 Depot Value Radar V1.0

Executive operational intelligence layer.

Analyzes:
- Fuel losses
- GSM capital
- Financial risk
- Operational control

Output:
- risk scores
- value zones
- executive priorities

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
        result = cur.fetchall()
        conn.close()
        return result
    except Exception:
        return []


def radar():

    signals = []


    # 1. FUEL ANALYSIS

    fuel = query("""
        SELECT
        SUM(deviation)
        FROM fuel_writeoffs
    """)

    fuel_loss = 0

    if fuel and fuel[0][0]:
        fuel_loss = fuel[0][0]


    if fuel_loss > 0:

        signals.append({
            "zone": "FUEL",
            "signal": "Fuel deviation detected",
            "metric": fuel_loss,
            "risk": "HIGH",
            "action": "FUEL_AUDIT"
        })


    # 2. GSM INVENTORY

    inventory = query("""
        SELECT
        COUNT(*),
        SUM(volume_liters)
        FROM gsm_inventory
    """)


    liters = 0

    if inventory and inventory[0][1]:
        liters = inventory[0][1]


    if liters > 0:

        signals.append({

            "zone": "INVENTORY",

            "signal":
                "GSM capital stored",

            "metric":
                liters,

            "risk":
                "MEDIUM",

            "action":
                "OPTIMIZE_STOCK"
        })


    # 3. FINANCE RISK

    finance = query("""
        SELECT
        COUNT(*)
        FROM fuel_finance
        WHERE risk_level IS NOT NULL
    """)


    if finance and finance[0][0] > 0:

        signals.append({

            "zone":
                "FINANCE",

            "signal":
                "Financial risk records",

            "metric":
                finance[0][0],

            "risk":
                "MEDIUM",

            "action":
                "REVIEW_FINANCE"
        })


    # 4. OPERATIONS

    events = query("""
        SELECT COUNT(*)
        FROM event_log
    """)


    if events and events[0][0] > 0:

        signals.append({

            "zone":
                "CONTROL",

            "signal":
                "Operational events tracked",

            "metric":
                events[0][0],

            "risk":
                "LOW",

            "action":
                "MAINTAIN_CONTROL"
        })


    score = 0

    for s in signals:

        if s["risk"] == "HIGH":
            score += 40

        elif s["risk"] == "MEDIUM":
            score += 20

        else:
            score += 5


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Depot Value Radar V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "depot":
            "ТЧ-20",

        "risk_score":
            score,

        "signals_detected":
            len(signals),

        "executive_priority":
            "IMMEDIATE_ACTION"
            if score >= 40
            else
            "MONITOR",

        "signals":
            signals
    }



if __name__ == "__main__":

    print(
        json.dumps(
            radar(),
            ensure_ascii=False,
            indent=2
        )
    )
