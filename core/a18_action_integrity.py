#!/usr/bin/env python3

"""
A18 Action Integrity Engine v1.0

READ ONLY.

Evaluates whether an active business record
has a valid executable next action.

No database writes.
"""

from datetime import datetime


def evaluate_action(
    next_step,
    deadline,
    today=None,
):
    """
    Return deterministic action integrity state.

    States:

        OK
        NO_DEADLINE
        OVERDUE
        NO_NEXT_STEP

    Priorities:

        NORMAL
        HIGH
        CRITICAL
    """

    if today is None:
        today = datetime.now().date()

    next_step = (next_step or "").strip()

    has_next_step = bool(next_step)

    if not has_next_step:
        return {
            "action_integrity": "NO_NEXT_STEP",
            "priority": "HIGH",
        }

    if not deadline or not str(deadline).strip():
        return {
            "action_integrity": "NO_DEADLINE",
            "priority": "HIGH",
        }

    raw_deadline = str(deadline).strip()

    parsed_deadline = None

    formats = (
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
    )

    for fmt in formats:
        try:
            if "T" in raw_deadline:
                parsed_deadline = datetime.strptime(
                    raw_deadline,
                    "%Y-%m-%dT%H:%M:%S",
                ).date()
            else:
                parsed_deadline = datetime.strptime(
                    raw_deadline,
                    fmt,
                ).date()

            break

        except ValueError:
            pass

    if parsed_deadline is None:
        return {
            "action_integrity": "NO_DEADLINE",
            "priority": "HIGH",
        }

    if parsed_deadline < today:
        return {
            "action_integrity": "OVERDUE",
            "priority": "CRITICAL",
        }

    if parsed_deadline == today:
        return {
            "action_integrity": "OK",
            "priority": "HIGH",
        }

    return {
        "action_integrity": "OK",
        "priority": "NORMAL",
    }


def summarize(actions):

    counts = {
        "OK": 0,
        "NO_DEADLINE": 0,
        "OVERDUE": 0,
        "NO_NEXT_STEP": 0,
    }

    for action in actions:

        state = action.get(
            "action_integrity",
            "NO_NEXT_STEP",
        )

        if state not in counts:
            counts[state] = 0

        counts[state] += 1

    critical = (
        counts["OVERDUE"]
    )

    attention = (
        counts["NO_DEADLINE"]
        + counts["NO_NEXT_STEP"]
        + counts["OVERDUE"]
    )

    return {
        "status":
            "ATTENTION"
            if attention
            else "OK",

        "total":
            len(actions),

        "ok":
            counts["OK"],

        "no_deadline":
            counts["NO_DEADLINE"],

        "overdue":
            counts["OVERDUE"],

        "no_next_step":
            counts["NO_NEXT_STEP"],

        "critical":
            critical,
    }
