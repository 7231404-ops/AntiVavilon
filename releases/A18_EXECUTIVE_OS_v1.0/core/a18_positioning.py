"""
A18.SYSTEMS Strategic Positioning Layer

Purpose:
Define who A18.SYSTEMS serves,
what problem it solves,
and how value is communicated.

Version:
A18_POSITIONING_v1.0
"""


A18_POSITIONING = {
    "brand": "A18.SYSTEMS",

    "category": {
        "old": "IT automation company",
        "new": "Operating System for Enterprise Change Management"
    },

    "core_statement": (
        "A18.SYSTEMS помогает собственникам создать "
        "управляемое предприятие, которое не зависит "
        "от ручного контроля отдельных людей."
    ),

    "main_principle": [
        "Сначала понять",
        "Потом изменить",
        "Потом автоматизировать"
    ],

    "primary_customer": {
        "role": "owner",
        "name": "Собственник предприятия",

        "main_questions": [
            "Где теряется прибыль?",
            "Где скрытые риски?",
            "Насколько бизнес прозрачен?",
            "От чего зависит устойчивость компании?",
            "Можно ли масштабировать систему?"
        ],

        "buys": [
            "снижение потерь",
            "управляемость",
            "прозрачность",
            "экономический эффект",
            "независимость от ручного контроля"
        ]
    },


    "secondary_users": {

        "executive": {
            "role": "Руководитель",

            "needs": [
                "контроль процессов",
                "скорость решений",
                "аналитика",
                "исполнение стратегии"
            ]
        },


        "team": {
            "role": "Команда",

            "needs": [
                "понятные процессы",
                "инструменты",
                "автоматизация"
            ]
        }
    },


    "architecture": {

        "owner_layer": {
            "name": "A18 Executive Intelligence",
            "purpose": "видение реального состояния бизнеса"
        },


        "management_layer": {
            "name": "A18 Control Center",
            "purpose": "контур управления изменениями"
        },


        "industry_layers": [

            "A18.RAIL",
            "A18.LEGAL",
            "A18.SALES",
            "A18.MEDIA"
        ],


        "technology_layer": [
            "AI Agents",
            "Python",
            "Event Driven Architecture",
            "Analytics Engine"
        ]
    },


    "commercial_entry": {

        "product": "A18 Executive Audit",

        "promise": (
            "Показать собственнику реальное состояние предприятия, "
            "найти зоны потерь и определить следующий шаг изменений."
        ),

        "duration": "14-30 дней"
    },


    "brand_formula": (

        "Собственник → Управляемость → "
        "Процессы → Данные → AI → "
        "Экономический эффект"
    )
}


def get_owner_message():

    return (
        "A18.SYSTEMS — операционная система управляемого бизнеса.\n\n"
        "Мы не внедряем цифровые решения.\n"
        "Мы помогаем собственнику сделать предприятие управляемым.\n\n"
        "Сначала понять.\n"
        "Потом изменить.\n"
        "Потом автоматизировать."
    )


if __name__ == "__main__":

    print(get_owner_message())
