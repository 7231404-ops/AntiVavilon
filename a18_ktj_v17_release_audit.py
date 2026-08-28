#!/usr/bin/env python3

"""
A18 KTJ V1.7 Release Candidate Audit

Validation layer before RC1 tag.

READ_ONLY
"""

import json
from pathlib import Path

import a18_ktj_v17_decision_history
import a18_ktj_v17_decision_status
import a18_ktj_v17_executive_dashboard


def run_audit():

    required = [
        "a18_ktj_v17_decision_history.py",
        "a18_ktj_v17_decision_memory_bridge.py",
        "a18_ktj_v17_decision_status.py",
        "a18_ktj_v17_executive_dashboard.py",
        "data/a18_ktj_decision_history.json"
    ]

    files = {}

    for item in required:
        files[item] = Path(item).exists()


    dashboard = (
        a18_ktj_v17_executive_dashboard
        .build_dashboard()
    )


    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.7 Release Audit",
        "mode": "OPERATIONAL",

        "files": files,

        "records":
            dashboard["decisions"],

        "high_risks":
            dashboard["high_risks"],

        "executive_status":
            dashboard["executive_status"],

        "release_candidate":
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
