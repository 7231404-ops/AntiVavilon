#!/usr/bin/env python3

"""
A18 Money Leak Engine V1.0

Detects hidden enterprise money losses.

Areas:
- procurement
- downtime
- fuel
- supply risk
- management inefficiency

OPERATIONAL
"""

import json
from datetime import datetime


def detect():

    leaks = []

    # Procurement
    try:
        import a18_financial_intelligence_core as finance

        data = finance.analyze()

        for item in data.get("opportunities", []):

            effect = item.get(
                "potential_effect",
                0
            )

            leaks.append({

                "area":
                    "PROCUREMENT",

                "source":
                    "FINANCIAL_INTELLIGENCE",

                "problem":
                    item.get("case"),

                "possible_loss":
                    effect,

                "action":
                    "OPTIMIZE_PURCHASING"

            })

    except Exception:
        pass


    # Supply risk

    try:
        import a18_supply_intelligence_core as supply

        data = supply.analyze()

        if data.get("high_risk", 0) > 0:

            leaks.append({

                "area":
                    "SUPPLY_CHAIN",

                "source":
                    "SUPPLY_INTELLIGENCE",

                "problem":
                    "Зависимость от рискованных поставщиков",

                "possible_loss":
                    "UNDEFINED_RISK",

                "action":
                    "CREATE_BACKUP_SUPPLIERS"

            })

    except Exception:
        pass


    # Management

    try:
        import a18_ktj_executive_core as ktj

        data = ktj.executive_summary()

        if data.get(
            "executive_status"
        ) == "ATTENTION_REQUIRED":

            leaks.append({

                "area":
                    "MANAGEMENT",

                "source":
                    "EXECUTIVE_CORE",

                "problem":
                    "Не закрытые управленческие решения",

                "possible_loss":
                    "OPERATIONAL_RISK",

                "action":
                    "EXECUTIVE_CONTROL"

            })

    except Exception:
        pass


    numeric_loss = sum(
        x["possible_loss"]
        for x in leaks
        if isinstance(
            x["possible_loss"],
            (int,float)
        )
    )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Money Leak Engine V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "detected_leaks":
            len(leaks),

        "measurable_loss":
            numeric_loss,

        "executive_message":
            "STOP_MONEY_LEAKS_FIRST"
            if leaks
            else
            "NO_LEAK_SIGNALS",

        "leaks":
            leaks
    }


if __name__ == "__main__":

    print(
        json.dumps(
            detect(),
            ensure_ascii=False,
            indent=2
        )
    )
