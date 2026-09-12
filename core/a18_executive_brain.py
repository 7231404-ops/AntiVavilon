"""
A18.SYSTEMS
Executive Brain v1.0

Единый управленческий слой принятия решений.

Цепочка:
Owner Question
    ↓
Executive OS
    ↓
Value Engine
    ↓
Owner Decision
    ↓
Executive Action
"""

from datetime import datetime

from core.a18_positioning import A18_POSITIONING
from core.a18_executive_os import executive_os
from core.a18_owner_decision import build_owner_decision


def executive_brain(
    problem="Отсутствие прозрачности движения ресурсов",
    monthly_loss=5000000
):

    executive = executive_os(
        problem,
        monthly_loss,
        0.20
    )

    owner = build_owner_decision(
        problem,
        monthly_loss
    )

    return {
        "system": A18_POSITIONING["brand"],

        "layer": "A18 Executive Brain",

        "timestamp": datetime.now().isoformat(),

        "customer": "Собственник предприятия",

        "strategic_goal":
            "Сделать предприятие более управляемым",

        "principle":
            "Сначала понять. Потом изменить. Потом автоматизировать.",

        "executive_os":
            executive,

        "owner_decision":
            owner,

        "next_action":
            "Запустить Executive Audit"
    }


if __name__ == "__main__":

    result = executive_brain()

    print("\n=== A18 EXECUTIVE BRAIN v1.0 ===\n")

    for key, value in result.items():
        print(key.upper() + ":")
        print(value)
        print()
