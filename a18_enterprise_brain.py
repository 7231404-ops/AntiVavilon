#!/usr/bin/env python3

"""
A18 Enterprise Brain V1.0

Executive decision intelligence layer.

Transforms operational signals
into management decisions.

OPERATIONAL
"""

import json
from datetime import datetime


def analyze_signals():

    decisions = []
    priority = "NORMAL"

    # Supply risk
    try:
        import a18_supply_intelligence_core

        supply = a18_supply_intelligence_core.analyze()

        if supply["high_risk"] > 0:
            priority = "HIGH"

            decisions.append({
                "area": "SUPPLY",
                "problem": "Высокий риск поставок",
                "action": "Проверить альтернативных поставщиков"
            })

    except Exception:
        pass


    # KTJ executive core
    try:
        import a18_ktj_executive_core

        ktj = (
            a18_ktj_executive_core
            .executive_summary()
        )

        if ktj["executive_status"] == "ATTENTION_REQUIRED":

            priority = "CRITICAL"

            decisions.append({
                "area": "OPERATIONS",
                "problem": "Требуется внимание руководителя",
                "action": "Проверить активные решения"
            })

    except Exception:
        pass


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Enterprise Brain V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "priority":
            priority,

        "decisions":
            decisions,

        "executive_action":
            "REVIEW_REQUIRED"
            if decisions
            else "NORMAL"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            analyze_signals(),
            ensure_ascii=False,
            indent=2
        )
    )
