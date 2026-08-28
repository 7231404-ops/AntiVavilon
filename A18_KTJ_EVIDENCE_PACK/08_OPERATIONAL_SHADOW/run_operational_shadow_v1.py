#!/usr/bin/env python3

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONTROL = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "CONTROL_ENGINE"
)

SHADOW = (
    ROOT
    / "08_OPERATIONAL_SHADOW"
)

RESULTS = (
    CONTROL
    / "control_results_v1.json"
)

OUTPUT = (
    SHADOW
    / "shadow_results.json"
)


def main():

    if not RESULTS.exists():

        raise SystemExit(
            f"CONTROL RESULTS NOT FOUND: {RESULTS}"
        )

    data = json.loads(
        RESULTS.read_text(
            encoding="utf-8"
        )
    )

    results = data.get(
        "results",
        []
    )

    findings_total = 0

    cases_with_findings = 0

    cases_without_findings = 0

    control_counts = {}

    severity_counts = {}

    classification_counts = {}

    for result in results:

        findings = result.get(
            "findings",
            []
        )

        if findings:

            cases_with_findings += 1

        else:

            cases_without_findings += 1

        for finding in findings:

            findings_total += 1

            control = finding.get(
                "control_id",
                "UNKNOWN"
            )

            severity = finding.get(
                "severity",
                "UNKNOWN"
            )

            classification = finding.get(
                "classification",
                "UNKNOWN"
            )

            control_counts[
                control
            ] = (
                control_counts.get(
                    control,
                    0
                )
                + 1
            )

            severity_counts[
                severity
            ] = (
                severity_counts.get(
                    severity,
                    0
                )
                + 1
            )

            classification_counts[
                classification
            ] = (
                classification_counts.get(
                    classification,
                    0
                )
                + 1
            )

    output = {

        "pilot_version": "1.6",

        "run_timestamp_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "mode": "SHADOW",

        "read_only": True,

        "production_db_write":
            False,

        "telegram_send":
            False,

        "automated_operational_decision":
            False,

        "human_review_required":
            True,

        "data_origin":
            data.get(
                "data_origin",
                "UNKNOWN"
            ),

        "total_cases":
            len(results),

        "cases_with_findings":
            cases_with_findings,

        "cases_without_findings":
            cases_without_findings,

        "total_findings":
            findings_total,

        "control_distribution":
            dict(
                sorted(
                    control_counts.items()
                )
            ),

        "severity_distribution":
            dict(
                sorted(
                    severity_counts.items()
                )
            ),

        "classification_distribution":
            dict(
                sorted(
                    classification_counts.items()
                )
            ),

        "status":
            "SHADOW_RUN_COMPLETE"
    }

    OUTPUT.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(
        "SHADOW_RUN: COMPLETE"
    )

    print(
        "MODE: SHADOW"
    )

    print(
        "READ_ONLY: TRUE"
    )

    print(
        "TOTAL_CASES:",
        output[
            "total_cases"
        ]
    )

    print(
        "CASES_WITH_FINDINGS:",
        output[
            "cases_with_findings"
        ]
    )

    print(
        "TOTAL_FINDINGS:",
        output[
            "total_findings"
        ]
    )

    print(
        "OUTPUT:",
        OUTPUT
    )


if __name__ == "__main__":
    main()

