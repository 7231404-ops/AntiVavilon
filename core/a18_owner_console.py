"""
A18.SYSTEMS
Owner Console v1.0

Интерфейс принятия решений собственника.

Соединяет:
- Owner Intelligence
- Executive OS
- Value Engine
"""

from datetime import datetime

from core.a18_owner_intelligence import owner_intelligence


def owner_console():

    intelligence = owner_intelligence()

    return {

        "system": "A18.SYSTEMS",

        "layer": "Owner Decision Interface",

        "timestamp":
            datetime.now().isoformat(),

        "owner_question":
            "Как сделать предприятие более управляемым?",

        "diagnosis":
            intelligence["diagnosis"],

        "economic_potential":
            intelligence["economic_potential"],

        "recommended_action":
            intelligence["decision"],

        "owner_decision":
            "WAITING",

        "next_step":
            "Executive Audit → карта потерь → проект изменений"
    }


def main():

    result = owner_console()

    print("\n=== A18 OWNER CONSOLE v1.0 ===\n")

    for key, value in result.items():

        print(key.upper() + ":")
        print(value)
        print()


if __name__ == "__main__":
    main()
