#!/usr/bin/env python3

"""
A18 KTJ Executive Core V1.0 Audit

Production validation layer.

READ_ONLY
"""

import json
from pathlib import Path

import a18_ktj_executive_core


def run_audit():

    required = [
        "a18_ktj_executive_core.py",
        "data/a18_ktj_decision_history.json",
        "data/a18_ktj_execution_tracker.json"
    ]

    files = {}

    for item in required:
        files[item] = Path(item).exists()


    report = (
        a18_ktj_executive_core
        .executive_summary()
    )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ Executive Core Audit",

        "mode":
            "READ_ONLY",

        "files":
            files,

        "decisions":
            report["decisions"],

        "execution":
            report["execution"],

        "executive_status":
            report["executive_status"],

        "production_ready":
            all(files.values())
    }


if __name__ == "__main__":

    print(
        json.dumps(
            run_audit(),
            ensure_ascii=False,
            indent=2
        )
    )
