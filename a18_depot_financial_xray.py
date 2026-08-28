#!/usr/bin/env python3

"""
A18 Depot Financial X-Ray V1.0

Financial visibility layer for depot.

Analyzes:
- fuel finance
- fuel writeoffs
- GSM inventory
- GSM movements
- capital concentration

OPERATIONAL
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path


DB_PATH = Path(
    "data/mustang_depot.db"
)


def query_value(table, column):

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        cur.execute(
            f"""
            SELECT SUM({column})
            FROM {table}
            """
        )

        value = cur.fetchone()[0]

        conn.close()

        return value or 0

    except Exception:

        return 0



def analyze():

    report = {

        "fuel": {},

        "inventory": {},

        "capital_signals": []

    }


    # Fuel analysis

    report["fuel"]["finance_total"] = query_value(
        "fuel_finance",
        "amount"
    )

    report["fuel"]["writeoff_total"] = query_value(
        "fuel_writeoffs",
        "amount"
    )


    if report["fuel"]["writeoff_total"] > 0:

        report["capital_signals"].append({

            "area":
                "FUEL",

            "signal":
                "Fuel writeoff detected",

            "action":
                "INVESTIGATE_VARIANCE",

            "priority":
                "HIGH"

        })


    # Inventory analysis

    report["inventory"]["stock_value"] = query_value(
        "gsm_inventory",
        "value"
    )


    report["inventory"]["movement_value"] = query_value(
        "gsm_movements",
        "value"
    )


    if report["inventory"]["stock_value"] > 0:

        report["capital_signals"].append({

            "area":
                "INVENTORY",

            "signal":
                "Capital locked in stock",

            "action":
                "OPTIMIZE_STOCK_TURNOVER",

            "priority":
                "HIGH"

        })


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Depot Financial X-Ray V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "depot":
            "ТЧ-20",

        "database":
            str(DB_PATH),

        "financial_snapshot":
            report,

        "signals":
            len(report["capital_signals"]),

        "executive_message":
            "MAKE_HIDDEN_VALUE_VISIBLE"

    }



if __name__ == "__main__":

    print(
        json.dumps(
            analyze(),
            ensure_ascii=False,
            indent=2
        )
    )
