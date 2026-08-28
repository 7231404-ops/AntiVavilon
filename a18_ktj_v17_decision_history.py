#!/usr/bin/env python3

"""
A18 KTJ V1.7 Decision History Engine

Stores executive decisions history.

READ_ONLY compatible
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

HISTORY = (
    ROOT /
    "data" /
    "a18_ktj_decision_history.json"
)


def load_history():

    if not HISTORY.exists():
        return []

    return json.loads(
        HISTORY.read_text(
            encoding="utf-8"
        )
    )


def save_history(items):

    HISTORY.write_text(
        json.dumps(
            items,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def add_decision(
    decision,
    reason,
    actions,
    priority
):

    history = load_history()

    event = {

        "id":
            len(history) + 1,

        "time":
            datetime.now().isoformat(),

        "priority":
            priority,

        "decision":
            decision,

        "reason":
            reason,

        "actions":
            actions,

        "status":
            "OPEN"
    }


    history.append(event)

    save_history(history)

    return event


def report():

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.7 Decision History",

        "mode":
            "OPERATIONAL",

        "records":
            len(load_history())
    }


if __name__ == "__main__":

    print(
        json.dumps(
            report(),
            ensure_ascii=False,
            indent=2
        )
    )
