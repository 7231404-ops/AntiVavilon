#!/usr/bin/env python3

"""
A18 KTJ V1.7 Decision Memory Bridge

Connects V1.6 Decision Engine
with V1.7 Decision History.

Stores executive decisions.

OPERATIONAL
"""

import json
from datetime import datetime

import a18_ktj_v16_executive_decision_report
import a18_ktj_v17_decision_history


def capture_decision():

    report = (
        a18_ktj_v16_executive_decision_report
        .build_report()
    )

    decision = report["decision"]

    signals = report["signals"]

    event = (
        a18_ktj_v17_decision_history
        .add_decision(
            decision=decision["decision"],
            reason=decision["reason"],
            actions=decision["actions"],
            priority=signals["priority"]
        )
    )

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.7 Decision Memory Bridge",
        "time": datetime.now().isoformat(),
        "mode": "OPERATIONAL",
        "captured": event
    }


if __name__ == "__main__":

    print(
        json.dumps(
            capture_decision(),
            ensure_ascii=False,
            indent=2
        )
    )
