from a18_os.core import connect
from datetime import datetime

STAGE_NAMES = {
    "pilot": "Пилот",
    "proposal": "Предложение",
    "lead": "Первичный контакт",
    "idea": "Идея",
    "completed": "Завершено"
}

def build_daily_report():
    with connect() as conn:
        # Общий потенциал активных сделок (исключая завершённые)
        total = conn.execute("""
            SELECT COALESCE(SUM(CAST(potential AS REAL)), 0)
            FROM pipeline
            WHERE stage != 'completed' AND CAST(potential AS REAL) > 0
        """).fetchone()[0]

        # Активные сделки (топ-5)
        rows = conn.execute("""
            SELECT client, product, stage, potential, next_step, next_step_deadline
            FROM pipeline
            WHERE stage != 'completed' AND CAST(potential AS REAL) > 0
            ORDER BY CAST(potential AS REAL) DESC
            LIMIT 5
        """).fetchall()

        # Просроченные задачи
        today = datetime.now().date().isoformat()
        overdue = conn.execute("""
            SELECT client, next_step, next_step_deadline
            FROM pipeline
            WHERE next_step_deadline IS NOT NULL
              AND DATE(next_step_deadline) < DATE(?)
              AND stage != 'completed'
        """, (today,)).fetchall()

    deals = []
    for r in rows:
        deals.append({
            "client": r[0],
            "product": r[1],
            "stage": STAGE_NAMES.get(r[2], r[2]),
            "potential": float(r[3] or 0),
            "next_step": r[4] or "Не задано",
            "deadline": r[5]
        })

    overdue_tasks = []
    for client, step, deadline in overdue:
        overdue_tasks.append(f"{client}: {step} (до {deadline})")

    # Топ-3 для "Сегодня: 3 действия"
    top3 = deals[:3]

    # Фокус дня – первое действие из топ-3
    today_focus = top3[0]["next_step"] if top3 else "Назначить следующий шаг"

    return {
        "total_potential": total,
        "active_deals": len(deals),
        "top_3_actions": top3,
        "overdue_tasks": overdue_tasks,
        "today_focus": today_focus
    }

def report_to_text(report):
    lines = [
        f"💰 СЕГОДНЯ: {len(report['top_3_actions'])} ДЕЙСТВИЯ ДЛЯ ВЫРУЧКИ",
        "──────────────────────────────",
        f"Активная воронка: {report['total_potential']:,.0f} ₸",
        f"Активных сделок: {report['active_deals']}",
    ]

    if report['overdue_tasks']:
        lines.append(f"\n⚠️ ПРОСРОЧЕНО ({len(report['overdue_tasks'])}):")
        for t in report['overdue_tasks'][:3]:
            lines.append(f"  • {t}")

    lines.append("\n🎯 ТОП-3 ДЕЙСТВИЯ:")
    for i, item in enumerate(report['top_3_actions'], 1):
        amount = f"{item['potential']:,.0f} ₸"
        lines.append(f"\n{i}. {item['client']}")
        lines.append(f"   Продукт: {item['product']}")
        lines.append(f"   Этап: {item['stage']}")
        lines.append(f"   Потенциал: {amount}")
        lines.append(f"   Действие: {item['next_step']}")

    lines.append(f"\n🎯 РЕШЕНИЕ ДНЯ")
    lines.append(f"   {report['today_focus']}")
    return "\n".join(lines)
