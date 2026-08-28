#!/usr/bin/env python3

"""
A18 KTJ Executive Alert v1.0

Назначение:
    Преобразует решение A18 OS Executive Command Center
    в управленческое сообщение для Telegram.

Принцип:
    Sovereign DB
        ↓
    KTJ Executive
        ↓
    KTJ Adapter
        ↓
    Decision Router
        ↓
    Executive Command Center
        ↓
    Executive Alert

ВАЖНО:
- Только чтение.
- БД не изменяет.
- Использует существующий Executive Command Center.
- По умолчанию ничего не отправляет.
"""

import json
from pathlib import Path

import a18_executive_command_center


ROOT = Path(__file__).resolve().parent


def build_executive_alert(
    start_date=None,
    end_date=None,
):
    """
    Формирует готовое управленческое сообщение.
    """

    report = (
        a18_executive_command_center
        .build_command_center(
            start_date=start_date,
            end_date=end_date,
        )
    )

    ktj = report["domains"]["KTJ"]

    lines = [
        "🚨 A18 OS — EXECUTIVE ALERT",
        "",
        f"Статус: {report['overall_status']}",
        f"Приоритет: {ktj['priority']}",
        f"Действие: {ktj['action']}",
        "",
        "📊 KTJ",
        f"Рисковых объектов: {ktj['risk_count']}",
        f"Общее отклонение: "
        f"{ktj['deviation_liters']:+.1f} л",
        f"Общее отклонение: "
        f"{ktj['deviation_pct']:+.1f}%",
        "",
        "🔎 Причина:",
        (
            report["top_priority"]["reason"]
            if report["top_priority"]
            else "Риски не выявлены."
        ),
        "",
        "➡️ Следующее действие:",
        report["next_action"],
        "",
        "Режим: READ_ONLY",
        "Источник: A18 OS Executive Command Center",
    ]

    return "\n".join(lines)


def main():

    message = build_executive_alert()

    print()
    print("=" * 75)
    print("A18 KTJ EXECUTIVE ALERT v1.0 — DRY RUN")
    print("=" * 75)
    print()
    print(message)
    print()
    print("=" * 75)
    print("SEND STATUS: NOT_SENT")
    print("MODE: READ_ONLY")
    print("=" * 75)


if __name__ == "__main__":
    main()
