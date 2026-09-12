"""
A18.SYSTEMS
Value Engine v1.1

Экономический слой принятия решений.

Принцип:
Не считать эффект до диагностики.
Сначала понять источник потерь.
Потом оценить потенциал изменения.
"""

from datetime import datetime


DEFAULT_IMPROVEMENT = 0.20


def calculate_value(
    problem,
    monthly_loss,
    improvement=None
):
    """
    Расчёт потенциального экономического эффекта.

    improvement:
    0.20 = 20%
    """

    if improvement is None:
        improvement = DEFAULT_IMPROVEMENT

    estimated_monthly = int(
        monthly_loss * improvement
    )

    annual_effect = estimated_monthly * 12


    return {

        "timestamp":
            datetime.now().isoformat(),


        "problem":
            problem,


        "current_loss":
            f"{monthly_loss:,} ₸ / месяц",


        "assumption":
            f"{int(improvement*100)}% потенциального улучшения",


        "potential_range":
            "10-30%",


        "estimated_effect":
            f"{estimated_monthly:,} ₸ / месяц",


        "annual_potential":
            f"{annual_effect:,} ₸ / год",


        "confidence":
            "LOW",


        "reason":
            "Нет подтверждённых операционных данных",


        "decision":
            "Запустить Executive Audit",


        "priority":
            "HIGH - требуется диагностика источников потерь"

    }


if __name__ == "__main__":

    result = calculate_value(
        "Отсутствие прозрачности движения ресурсов",
        5000000
    )

    print("\n=== A18 VALUE ENGINE v1.1 ===\n")

    for key, value in result.items():
        print(f"{key}: {value}")


