#!/usr/bin/env python3

import re
import sqlite3
from datetime import date, datetime


FOCUS_STAGES = {
    "contacted",
    "proposal",
    "pilot",
    "negotiation",
}

WAITING_MARKERS = (
    "ожидать ответ",
    "ожидание ответа",
    "ожидать внешнего ответа",
)


def _money(value):
    return f"{float(value or 0):,.0f}".replace(",", " ")


def _latest_planned_date(text):
    values = re.findall(
        r"\b\d{2}\.\d{2}\.\d{4}\b",
        str(text or ""),
    )
    parsed = []

    for value in values:
        try:
            parsed.append(
                datetime.strptime(value, "%d.%m.%Y").date()
            )
        except ValueError:
            continue

    return max(parsed) if parsed else None


def _is_waiting(row, report_date):
    next_step = str(row["next_step"] or "").lower()

    if not any(
        marker in next_step
        for marker in WAITING_MARKERS
    ):
        return False

    planned_date = _latest_planned_date(next_step)

    return (
        planned_date is None
        or planned_date > report_date
    )


def today_report_text(db_path, report_date=None):
    report_date = report_date or date.today()

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row

        active_rows = conn.execute(
            """
            SELECT client, product, stage, potential, next_step
            FROM pipeline
            WHERE lower(trim(stage)) NOT IN ('closed', 'archived')
            ORDER BY
                CASE
                    WHEN CAST(potential AS REAL) > 0 THEN 0
                    ELSE 1
                END,
                CAST(potential AS REAL) DESC,
                id
            """
        ).fetchall()

    if not active_rows:
        return "\n".join([
            "💰 СЕГОДНЯ",
            "──────────────────────────────",
            "Активная воронка пуста.",
            "Подтверждённых действий нет.",
        ])

    total_potential = sum(
        float(row["potential"] or 0)
        for row in active_rows
    )

    focus_rows = [
        row for row in active_rows
        if str(row["stage"]).strip().lower() in FOCUS_STAGES
    ]

    waiting_rows = [
        row for row in focus_rows
        if _is_waiting(row, report_date)
    ]

    action_rows = [
        row for row in focus_rows
        if not _is_waiting(row, report_date)
    ]

    backlog_count = len(active_rows) - len(focus_rows)

    if action_rows:
        count = len(action_rows)
        word = "ДЕЙСТВИЕ" if count == 1 else "ДЕЙСТВИЯ"
        title = f"💰 СЕГОДНЯ: {count} {word}"
    elif waiting_rows:
        title = "💰 СЕГОДНЯ: ОЖИДАНИЕ ВНЕШНЕГО ОТВЕТА"
    else:
        title = "💰 СЕГОДНЯ: ПОДТВЕРЖДЁННЫХ ДЕЙСТВИЙ НЕТ"

    lines = [
        title,
        "──────────────────────────────",
        f"Активная воронка: {_money(total_potential)} ₸",
    ]

    for number, row in enumerate(action_rows, 1):
        lines.extend([
            "",
            f"{number}. {row['client']}",
            f"Продукт: {row['product']}",
            f"Этап: {row['stage']}",
            f"Потенциал: {_money(row['potential'])} ₸",
            f"Действие: {row['next_step'] or 'Не задано'}",
        ])

    for row in waiting_rows:
        lines.extend([
            "",
            f"⏳ {row['client']}",
            f"Продукт: {row['product']}",
            f"Этап: {row['stage']}",
            f"Потенциал: {_money(row['potential'])} ₸",
            "Статус: ожидается внешний ответ",
            f"Запланировано: {row['next_step']}",
        ])

    if backlog_count:
        lines.extend([
            "",
            f"📥 Backlog без действия на сегодня: {backlog_count}",
        ])

    lines.extend(["", "🎯 РЕШЕНИЕ ДНЯ"])

    if action_rows:
        lines.extend([
            f"Начать с: {action_rows[0]['client']}",
            f"Первое действие: {action_rows[0]['next_step']}",
        ])
    elif waiting_rows:
        lines.extend([
            "Не дублировать контакт раньше запланированного срока.",
            f"Контроль: {waiting_rows[0]['next_step']}",
        ])
    else:
        lines.append(
            "Сначала назначить конкретный следующий шаг и срок."
        )

    return "\n".join(lines)
