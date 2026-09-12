"""
A18.SYSTEMS
Owner Decision Intelligence v1.0
"""

from datetime import datetime

from core.a18_positioning import A18_POSITIONING
from core.a18_value_engine import calculate_value


def build_owner_decision(
    problem="Отсутствие прозрачности движения ресурсов",
    monthly_loss=5000000
):

    value = calculate_value(
        problem,
        monthly_loss
    )

    return {
        "system": A18_POSITIONING["brand"],

        "audience":
            "Собственник предприятия",

        "timestamp":
            datetime.now().isoformat(),

        "owner_question":
            "Как сделать предприятие более управляемым?",

        "diagnosis": {
            "problem": problem,

            "risk":
                "Потеря контроля над процессами и скрытые операционные потери"
        },

        "economic_potential":
            value,

        "decision": {
            "action":
                "Запустить Executive Audit",

            "reason":
                "Необходимо подтвердить причины потерь реальными данными",

            "next_step":
                "Сбор данных процессов предприятия"
        },

        "status":
            "WAITING FOR OWNER DECISION"
    }


if __name__ == "__main__":

    result = build_owner_decision()

    print("\n=== A18 OWNER DECISION INTELLIGENCE v1.0 ===\n")

    for key, value in result.items():
        print(key.upper() + ":")
        print(value)
        print()

