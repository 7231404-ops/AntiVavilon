"""
A18.SYSTEMS
Executive OS v1.2

Owner-centric decision layer.

Принцип:
Собственник → Управляемость → Процессы → Данные → AI → Экономический эффект
"""

from datetime import datetime

from core.a18_positioning import A18_POSITIONING
from core.a18_value_engine import calculate_value


def executive_decision(problem):

    return {
        "owner_question":
            f"Почему возникает проблема: {problem}?",

        "diagnosis":
            "Необходимо определить первопричину, а не устранять симптом.",

        "process_change":
            "Изменить процесс, который является источником потерь.",

        "technology_need":
            "Автоматизация применяется только после понимания процесса и цели.",

        "expected_effect": [
            "снижение потерь",
            "повышение прозрачности",
            "ускорение управленческих решений",
            "рост управляемости"
        ],

        "next_step":
            "Executive Audit"
    }


def executive_os(
        problem="Отсутствие прозрачности движения ресурсов",
        monthly_loss=5000000,
        improvement=0.20
):

    decision = executive_decision(problem)

    value = calculate_value(
        problem,
        monthly_loss,
        improvement
    )

    return {

        "system":
            A18_POSITIONING["brand"],

        "customer":
            "Собственник предприятия",

        "timestamp":
            datetime.now().isoformat(),

        "strategic_question":
            "Как сделать предприятие более управляемым?",

        "decision":
            decision,

        "economic_effect":
            value
    }


def main():

    result = executive_os()

    print("\n=== A18 EXECUTIVE OS v1.2 ===\n")

    for key, value in result.items():

        print(f"{key.upper()}:")
        print(value)
        print()


if __name__ == "__main__":
    main()
