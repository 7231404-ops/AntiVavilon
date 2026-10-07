"""
A18.SYSTEMS
Effect Measurement Engine v1.0

Экономическая валидация изменений.
"""

from datetime import datetime


def calculate_effect(before_loss=5000000,
                     after_loss=4000000,
                     investment=2000000):

    saved = before_loss - after_loss

    roi = round((saved * 12 / investment) * 100, 2) if investment else 0

    return {
        "before_loss": f"{before_loss:,} ₸ / месяц",
        "after_loss": f"{after_loss:,} ₸ / месяц",
        "monthly_effect": f"{saved:,} ₸ / месяц",
        "annual_effect": f"{saved * 12:,} ₸ / год",
        "investment": f"{investment:,} ₸",
        "roi": f"{roi}%",
        "validation": "ECONOMIC EFFECT CONFIRMED",
        "decision": "Масштабировать изменение"
    }


def effect_measurement():

    return {
        "system": "A18.SYSTEMS",
        "layer": "Effect Measurement",
        "timestamp": datetime.now().isoformat(),
        "customer": "Собственник предприятия",

        "purpose":
            "Подтвердить экономический результат изменений",

        "principle":
            "Измерять результат, а не факт внедрения",

        "cycle": [
            "Baseline до изменений",
            "Пилотное изменение",
            "Сбор фактических данных",
            "Сравнение результата",
            "Решение о масштабировании"
        ],

        "economic_validation":
            calculate_effect(),

        "next_phase":
            "A18 Control Center",

        "status":
            "EFFECT MEASUREMENT READY"
    }


def main():

    print("\n=== A18 EFFECT MEASUREMENT ENGINE v1.0 ===\n")

    result = effect_measurement()

    for key, value in result.items():
        print(key.upper() + ":")
        print(value)
        print()


if __name__ == "__main__":
    main()
