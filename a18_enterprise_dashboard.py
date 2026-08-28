#!/usr/bin/env python3

"""
A18 Enterprise Dashboard V1.1

Unified executive command center.

Includes:
- Supply Intelligence
- Executive Core
- Action Memory
- Learning Loop
- Financial Intelligence

OPERATIONAL
"""

import json
from datetime import datetime


def safe_import(module_name, function):

    try:
        module = __import__(module_name)
        return getattr(module, function)()

    except Exception as e:

        return {
            "error": str(e)
        }


def build_dashboard():

    supply = safe_import(
        "a18_supply_intelligence_core",
        "analyze"
    )

    executive = safe_import(
        "a18_ktj_executive_core",
        "executive_summary"
    )

    actions = safe_import(
        "a18_action_memory",
        "report"
    )

    learning = safe_import(
        "a18_learning_loop",
        "analyze_learning"
    )

    finance = safe_import(
        "a18_financial_intelligence_core",
        "analyze"
    )


    alerts = []


    if supply.get("high_risk", 0) > 0:

        alerts.append({
            "area": "SUPPLY",
            "level": "HIGH",
            "message":
                "Обнаружен риск поставок"
        })


    if executive.get(
        "executive_status"
    ) == "ATTENTION_REQUIRED":

        alerts.append({
            "area": "OPERATIONS",
            "level": "CRITICAL",
            "message":
                "Требуется внимание руководителя"
        })


    if finance.get(
        "potential_effect",
        0
    ) > 0:

        alerts.append({
            "area": "FINANCE",
            "level": "OPPORTUNITY",
            "message":
                "Обнаружен финансовый потенциал"
        })


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Enterprise Dashboard V1.1",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "command_status":
            "ATTENTION_REQUIRED"
            if alerts
            else "NORMAL",

        "alerts":
            alerts,

        "financial_intelligence":
            finance,

        "supply":
            supply,

        "decisions":
            executive,

        "execution":
            actions,

        "learning":
            learning
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_dashboard(),
            ensure_ascii=False,
            indent=2
        )
    )
