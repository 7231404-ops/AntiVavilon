"""
A18.SYSTEMS
Owner Intelligence v1.0

Цифровой советник собственника.

Назначение:
- анализ управленческой ситуации
- выявление риска
- формирование решения собственника
- переход к Executive Audit
"""

from datetime import datetime

from core.a18_value_engine import calculate_value


def owner_intelligence(
    problem="Отсутствие прозрачности движения ресурсов",
    monthly_loss=5000000
):

    economic = calculate_value(
        problem,
        monthly_loss
    )

    return {

        "system":
            "A18.SYSTEMS",

        "role":
            "Цифровой советник собственника",

        "timestamp":
            datetime.now().isoformat(),

        "owner_question":
            "Где предприятие теряет управляемость?",


        "situation":

            {
                "problem":
                    problem,

                "risk":
                    "Собственник принимает решения без полной картины предприятия",

                "impact":
                    [
                        "скрытые потери",
                        "низкая прозрачность",
                        "замедление решений",
                        "зависимость от отдельных сотрудников"
                    ]
            },


        "diagnosis":

            {
                "root_cause":
                    "Отсутствует единый контур управления процессами и данными",

                "principle":
                    "Сначала понять. Потом изменить. Потом автоматизировать."
            },


        "economic_potential":
            economic,


        "decision":

            {
                "action":
                    "Запустить Executive Audit",

                "purpose":
                    "Подтвердить реальные причины потерь",

                "result":
                    "Карта потерь, рисков и возможностей изменений"
            },


        "next_step":

            "Сбор данных процессов предприятия"
    }


def main():

    result = owner_intelligence()


    print("\n=== A18 OWNER INTELLIGENCE v1.0 ===\n")

    for key, value in result.items():

        print(f"{key.upper()}:")
        print(value)
        print()


if __name__ == "__main__":
    main()
