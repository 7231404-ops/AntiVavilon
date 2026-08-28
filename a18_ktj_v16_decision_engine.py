#!/usr/bin/env python3

"""
A18 KTJ V1.6 Decision Engine

Converts intelligence signals
into executive recommendations.

READ_ONLY
"""

import json
from datetime import datetime


def make_decision(priority, forecast, deviation_pct):

    if priority == "CRITICAL":
        return {
            "decision": "ESCALATE",
            "reason": "Критический уровень риска",
            "actions": [
                "Немедленная проверка",
                "Доклад руководителю"
            ]
        }

    if forecast == "RISK_INCREASE_EXPECTED":
        return {
            "decision": "INSPECT",
            "reason": "Ожидается рост риска",
            "actions": [
                "Проверить причины отклонения",
                "Провести контрольные измерения"
            ]
        }

    if deviation_pct >= 5:
        return {
            "decision": "REVIEW",
            "reason": "Обнаружено существенное отклонение",
            "actions": [
                "Проверить первичные данные",
                "Сверить факт и план"
            ]
        }

    return {
        "decision": "MONITOR",
        "reason": "Отклонения в норме",
        "actions": [
            "Продолжать наблюдение"
        ]
    }


def build_report():

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.6 Decision Engine",
        "time": datetime.now().isoformat(),
        "mode": "READ_ONLY",

        "decision": make_decision(
            priority="HIGH",
            forecast="STABLE_EXPECTED",
            deviation_pct=5
        )
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
