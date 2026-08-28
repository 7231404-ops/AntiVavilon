#!/usr/bin/env python3

"""
A18 Action Resolution Engine v1.0

READ ONLY.

Converts Action Integrity findings into
deterministic business-action proposals.

NO database writes.
NO client messages.
NO deadline mutation.
NO autonomous execution.
"""

from datetime import datetime, timedelta


def propose_action(action, today=None):
    """
    Generate a proposed resolution for one action.

    Output is advisory only.
    """

    if today is None:
        today = datetime.now().date()

    integrity = action.get(
        "action_integrity",
        "UNKNOWN",
    )

    client = action.get("client", "")
    next_step = (
        action.get("next_step") or ""
    ).strip()

    potential = float(
        action.get("potential") or 0
    )

    base = {
        "id": action.get("id"),
        "client": client,
        "product": action.get("product", ""),
        "current_integrity": integrity,
        "current_priority": action.get(
            "priority",
            "NORMAL",
        ),
        "potential": potential,
        "proposal_status": "PROPOSED",
        "execution": "MANUAL_REVIEW_REQUIRED",
    }

    if integrity == "OVERDUE":

        return {
            **base,
            "resolution": "REVIEW_OVERDUE_ACTION",
            "recommended_action":
                "Проверить просроченное действие "
                "и назначить новый срок.",
            "suggested_deadline":
                str(today + timedelta(days=1)),
            "reason":
                "Срок действия уже истёк.",
        }

    if integrity == "NO_DEADLINE":

        if potential > 0:
            days = 1
            priority = "CRITICAL"
        else:
            days = 3
            priority = "HIGH"

        return {
            **base,
            "resolution": "SET_ACTION_DEADLINE",
            "recommended_action":
                "Назначить конкретный срок "
                "исполнения следующего шага.",
            "suggested_deadline":
                str(today + timedelta(days=days)),
            "suggested_priority": priority,
            "reason":
                "Следующий шаг существует, "
                "но отсутствует deadline.",
        }

    if integrity == "NO_NEXT_STEP":

        return {
            **base,
            "resolution": "DEFINE_NEXT_STEP",
            "recommended_action":
                "Определить одно конкретное "
                "исполняемое следующее действие.",
            "suggested_deadline":
                str(today + timedelta(days=1)),
            "reason":
                "У записи отсутствует next step.",
        }

    if integrity == "OK":

        return {
            **base,
            "resolution": "NO_ACTION_REQUIRED",
            "recommended_action":
                "Оставить действие без изменений.",
            "reason":
                "Action Integrity находится в норме.",
        }

    return {
        **base,
        "resolution": "MANUAL_REVIEW",
        "recommended_action":
            "Провести ручную проверку записи.",
        "reason":
            "Неизвестное состояние integrity.",
    }


def resolve(actions, today=None):

    proposals = []

    for action in actions:
        proposals.append(
            propose_action(
                action,
                today=today,
            )
        )

    summary = {
        "total": len(proposals),
        "set_deadline": 0,
        "review_overdue": 0,
        "define_next_step": 0,
        "no_action": 0,
        "manual_review": 0,
    }

    for proposal in proposals:

        resolution = proposal["resolution"]

        if resolution == "SET_ACTION_DEADLINE":
            summary["set_deadline"] += 1

        elif resolution == "REVIEW_OVERDUE_ACTION":
            summary["review_overdue"] += 1

        elif resolution == "DEFINE_NEXT_STEP":
            summary["define_next_step"] += 1

        elif resolution == "NO_ACTION_REQUIRED":
            summary["no_action"] += 1

        else:
            summary["manual_review"] += 1

    return {
        "engine": "A18 Action Resolution Engine",
        "version": "1.0",
        "mode": "READ_ONLY",
        "execution_policy":
            "MANUAL_REVIEW_REQUIRED",
        "summary": summary,
        "proposals": proposals,
    }
