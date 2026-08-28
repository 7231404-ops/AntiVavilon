#!/usr/bin/env python3

"""
A18 KTJ V1.7 Decision Status Manager

Decision lifecycle management.

OPERATIONAL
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


def save_history(data):

    HISTORY.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def update_status(
    decision_id,
    status,
    comment=""
):

    history = load_history()

    for item in history:

        if item.get("id") == decision_id:

            item["status"] = status

            item["last_update"] = (
                datetime.now()
                .isoformat()
            )

            item["comment"] = comment

            save_history(history)

            return item


    return {
        "error": "DECISION_NOT_FOUND"
    }


def report():

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.7 Decision Status Manager",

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
