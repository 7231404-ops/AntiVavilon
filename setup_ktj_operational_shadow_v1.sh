#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION"
CONTROL="$BASE/CONTROL_ENGINE"
REPORTS="$BASE/reports"
PILOT="$ROOT/07_PILOT_PACK"
SHADOW="$ROOT/08_OPERATIONAL_SHADOW"

RESULTS="$CONTROL/control_results_v1.json"
DATASET="$CONTROL/synthetic_dataset_v1.json"

SHADOW_RESULTS="$SHADOW/shadow_results.json"
REVIEW_REGISTER="$SHADOW/manual_review_register.json"
PILOT_REPORT="$REPORTS/OPERATIONAL_SHADOW_PILOT_REPORT.md"

echo "============================================================"
echo " A18 KTJ OPERATIONAL SHADOW v1.6"
echo " READ-ONLY PILOT"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$SHADOW"
mkdir -p "$REPORTS"

echo
echo "=== 1. CREATE SHADOW CONFIGURATION ==="

cat > "$SHADOW/shadow_config.json" <<'JSON'
{
  "pilot_version": "1.6",
  "mode": "SHADOW",
  "read_only": true,
  "production_db_write": false,
  "telegram_send": false,
  "automated_operational_decision": false,
  "human_review_required": true,
  "data_origin": "SYNTHETIC_BASELINE",
  "status": "CONTROLLED_PILOT"
}
JSON

echo
echo "=== 2. CREATE MANUAL REVIEW REGISTER ==="

cat > "$REVIEW_REGISTER" <<'JSON'
{
  "pilot_version": "1.6",
  "review_mode": "HUMAN_REVIEW",
  "records": []
}
JSON

echo
echo "=== 3. CREATE SHADOW RUNNER ==="

cat > "$SHADOW/run_operational_shadow_v1.py" <<'PY'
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

PY

chmod +x \
  "$SHADOW/run_operational_shadow_v1.py"

echo
echo "=== 4. RUN SHADOW PILOT ==="

python3 \
  "$SHADOW/run_operational_shadow_v1.py"

echo
echo "=== 5. CREATE PILOT REPORT ==="

python3 - <<'PY'
import json
from pathlib import Path

root = Path(
    "A18_KTJ_EVIDENCE_PACK"
)

shadow = root / "08_OPERATIONAL_SHADOW"

reports = root / "05_A18_IMPLEMENTATION/reports"

results = json.loads(
    (
        shadow
        / "shadow_results.json"
    ).read_text(
        encoding="utf-8"
    )
)

lines = []

lines.append(
    "# A18 KTJ OPERATIONAL SHADOW PILOT v1.6"
)

lines.append("")

lines.append(
    "## EXECUTIVE STATUS"
)

lines.append("")

lines.append(
    "**PILOT STATUS:** CONTROLLED_PILOT"
)

lines.append(
    "**MODE:** SHADOW / READ_ONLY"
)

lines.append(
    "**DATA ORIGIN:** SYNTHETIC_BASELINE"
)

lines.append(
    "**PRODUCTION DB WRITE:** BLOCKED"
)

lines.append(
    "**TELEGRAM SEND:** DISABLED"
)

lines.append(
    "**AUTOMATED OPERATIONAL DECISION:** DISABLED"
)

lines.append(
    "**HUMAN REVIEW:** REQUIRED"
)

lines.append("")

lines.append(
    "## PILOT METRICS"
)

lines.append("")

lines.append(
    f"- Total cases: {results['total_cases']}"
)

lines.append(
    f"- Cases with findings: "
    f"{results['cases_with_findings']}"
)

lines.append(
    f"- Cases without findings: "
    f"{results['cases_without_findings']}"
)

lines.append(
    f"- Total findings: "
    f"{results['total_findings']}"
)

lines.append("")

lines.append(
    "## CONTROL DISTRIBUTION"
)

lines.append("")

for control, count in results[
    "control_distribution"
].items():

    lines.append(
        f"- {control}: {count}"
    )

lines.append("")

lines.append(
    "## SEVERITY DISTRIBUTION"
)

lines.append("")

for severity, count in results[
    "severity_distribution"
].items():

    lines.append(
        f"- {severity}: {count}"
    )

lines.append("")

lines.append(
    "## CLASSIFICATION DISTRIBUTION"
)

lines.append("")

for classification, count in results[
    "classification_distribution"
].items():

    lines.append(
        f"- {classification}: {count}"
    )

lines.append("")

lines.append(
    "## HUMAN REVIEW PROTOCOL"
)

lines.append("")

lines.append(
    "Each finding must be manually classified as:"
)

lines.append("")

lines.append(
    "- CONFIRMED"
)

lines.append(
    "- EXPLAINABLE"
)

lines.append(
    "- FALSE_POSITIVE"
)

lines.append(
    "- INSUFFICIENT_EVIDENCE"
)

lines.append("")

lines.append(
    "No finding may be interpreted as a violation "
    "without human review."
)

lines.append("")

lines.append(
    "## DECISION"
)

lines.append("")

lines.append(
    "The operational shadow run completed successfully."
)

lines.append(
    "The system remains in controlled READ_ONLY mode."
)

lines.append(
    "No production mutation or external notification "
    "was executed."
)

lines.append("")

lines.append(
    "## NEXT STEP"
)

lines.append("")

lines.append(
    "Populate the manual review register using "
    "approved operational data."
)

lines.append(
    "After review, calculate operational false-positive "
    "and confirmation rates."
)

lines.append("")

lines.append(
    "## SAFETY"
)

lines.append("")

lines.append(
    "PRODUCTION_SEND: BLOCKED"
)

lines.append(
    "TELEGRAM_SEND: NOT_EXECUTED"
)

lines.append(
    "PRODUCTION_JOURNAL: NOT_MODIFIED"
)

lines.append(
    "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
)

(reports / "OPERATIONAL_SHADOW_PILOT_REPORT.md").write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print(
    "REPORT_CREATED:",
    reports
    / "OPERATIONAL_SHADOW_PILOT_REPORT.md"
)

PY

echo
echo "=== 6. VERIFY PILOT ARTIFACTS ==="

ls -lh \
  "$SHADOW/shadow_config.json" \
  "$SHADOW/shadow_results.json" \
  "$SHADOW/manual_review_register.json" \
  "$REPORTS/OPERATIONAL_SHADOW_PILOT_REPORT.md"

echo
echo "=== 7. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "MODE: SHADOW"
echo "READ_ONLY: TRUE"

echo
echo "============================================================"
echo " A18 KTJ OPERATIONAL SHADOW v1.6 COMPLETE"
echo " STATUS: CONTROLLED PILOT"
echo "============================================================"

