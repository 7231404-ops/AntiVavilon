#!/usr/bin/env python3

"""
A18 Depot Value Engine V1.0

Operational value intelligence for depot.

Analyzes:
- fuel
- inventory
- repairs
- actions
- operational risks

OPERATIONAL
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path


DB_PATH = Path(
    "data/mustang_depot.db"
)


def check_db():

    result = {
        "database":
            str(DB_PATH),

        "available":
            False,

        "tables":
            []
    }


    if DB_PATH.exists():

        result["available"] = True

        try:
            conn = sqlite3.connect(
                DB_PATH
            )

            cur = conn.cursor()

            cur.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                """
            )

            result["tables"] = [
                x[0]
                for x in cur.fetchall()
            ]

            conn.close()

        except Exception as e:

            result["error"] = str(e)


    return result



def analyze():

    db = check_db()

    opportunities = []


    tables = db.get(
        "tables",
        []
    )


    if "fuel_finance" in tables:

        opportunities.append({

            "area":
                "FUEL",

            "signal":
                "Fuel finance data available",

            "action":
                "ANALYZE_FUEL_EFFICIENCY",

            "priority":
                "HIGH"

        })


    if "gsm_inventory" in tables:

        opportunities.append({

            "area":
                "INVENTORY",

            "signal":
                "GSM inventory available",

            "action":
                "OPTIMIZE_STOCK_LEVEL",

            "priority":
                "HIGH"

        })


    if "repairs" in tables:

        opportunities.append({

            "area":
                "REPAIRS",

            "signal":
                "Repair data available",

            "action":
                "REDUCE_DOWNTIME",

            "priority":
                "CRITICAL"

        })


    if not opportunities:

        opportunities.append({

            "area":
                "SYSTEM",

            "signal":
                "Need operational data connection",

            "action":
                "CONNECT_DEPOT_DATA",

            "priority":
                "NORMAL"

        })


    high = len(
        [
            x for x in opportunities
            if x["priority"]
            in
            [
                "HIGH",
                "CRITICAL"
            ]
        ]
    )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Depot Value Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "depot":
            "ТЧ-20",

        "database_status":
            db,

        "value_signals":
            len(opportunities),

        "priority_signals":
            high,

        "opportunities":
            opportunities,

        "executive_message":
            "CONNECT_OPERATIONAL_VALUE_TO_CAPITAL"

    }



if __name__ == "__main__":

    print(
        json.dumps(
            analyze(),
            ensure_ascii=False,
            indent=2
        )
    )
