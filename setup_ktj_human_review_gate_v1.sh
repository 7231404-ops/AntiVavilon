#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION"
CONTROL="$BASE/CONTROL_ENGINE"
REPORTS="$BASE/reports"
SHADOW="$ROOT/08_OPERATIONAL_SHADOW"

RESULTS="$CONTROL/control_results_v1.json"
DATASET="$CONTROL/synthetic_dataset_v1.json"
SHADOW_RESULTS="$SHADOW/shadow_results.json"

REVIEW_REGISTER="$SHADOW/manual_review_register.json"
ANALYTICS="$SHADOW/human_review_analytics.json"
REPORT="$REPORTS/HUMAN_REVIEW_ANALYTICS_GATE_REPORT.md"

echo "============================================================"
echo " A18 KTJ HUMAN REVIEW GATE v1.7"
echo " PILOT ANALYTICS + GO / NO-GO"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$SHADOW"
mkdir -p "$REPORTS"

echo
echo "=== 1. CREATE HUMAN REVIEW REGISTER ==="

python3 - <<'PY'
import json
from pathlib import Path

root = Path("A18_KTJ_EVIDENCE_PACK")
results_path = (
    root
    / "05_A18_IMPLEMENTATION"
    / "CONTROL_ENGINE"
    / "control_results_v1.json"
)

register_path = (
    root
    / "08_OPERATIONAL_SHADOW"
    / "manual_review_register.json"
)

data = json.loads(
    results_path.read_text(
        encoding="utf-8"
    )
)

records = []

for result in data.get("results", []):

    case_id = result.get(
        "case_id"
    )

    findings = result.get(
        "findings",
        []
    )

    for finding in findings:

        records.append({
            "review_id": (
                f"REVIEW-{case_id}-"
                f"{finding.get('control_id', 'UNKNOWN')}"
            ),

            "case_id": case_id,

            "control_id": finding.get(
                "control_id"
            ),

            "severity": finding.get(
                "severity"
            ),

            "classification": finding.get(
                "classification"
            ),

            "finding_text": finding.get(
                "message",
                finding.get(
                    "description",
                    ""
                )
            ),

            "review_status": "PENDING",

            "reviewer_decision": None,

            "reviewer_comment": None,

            "evidence_sufficient": None,

            "reviewed_at": None
        })

register = {
    "pilot_version": "1.7",

    "review_mode":
        "HUMAN_REVIEW",

    "data_origin":
        "SYNTHETIC_BASELINE",

    "review_status":
        "PENDING",

    "allowed_decisions": [
        "CONFIRMED",
        "EXPLAINABLE",
        "FALSE_POSITIVE",
        "INSUFFICIENT_EVIDENCE"
    ],

    "records": records
}

register_path.write_text(
    json.dumps(
        register,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(
    "REVIEW_REGISTER_CREATED:",
    register_path
)

print(
    "REVIEW_RECORDS:",
    len(records)
)

PY

echo
echo "=== 2. CREATE ANALYTICS ENGINE ==="

cat > "$SHADOW/human_review_analytics_v1.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SHADOW = (
    ROOT
    / "08_OPERATIONAL_SHADOW"
)

REPORTS = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "reports"
)

REGISTER = (
    SHADOW
    / "manual_review_register.json"
)

ANALYTICS = (
    SHADOW
    / "human_review_analytics.json"
)

REPORT = (
    REPORTS
    / "HUMAN_REVIEW_ANALYTICS_GATE_REPORT.md"
)


ALLOWED_DECISIONS = {
    "CONFIRMED",
    "EXPLAINABLE",
    "FALSE_POSITIVE",
    "INSUFFICIENT_EVIDENCE",
}


def main():

    if not REGISTER.exists():

        raise SystemExit(
            f"REVIEW REGISTER NOT FOUND: "
            f"{REGISTER}"
        )

    data = json.loads(
        REGISTER.read_text(
            encoding="utf-8"
        )
    )

    records = data.get(
        "records",
        []
    )

    total = len(
        records
    )

    decision_counts = Counter()

    control_stats = defaultdict(
        Counter
    )

    severity_stats = defaultdict(
        Counter
    )

    invalid_records = []

    reviewed = 0

    for record in records:

        decision = record.get(
            "reviewer_decision"
        )

        control = record.get(
            "control_id",
            "UNKNOWN"
        )

        severity = record.get(
            "severity",
            "UNKNOWN"
        )

        if decision:

            if decision not in ALLOWED_DECISIONS:

                invalid_records.append({
                    "review_id":
                        record.get(
                            "review_id"
                        ),

                    "invalid_decision":
                        decision,
                })

            else:

                reviewed += 1

                decision_counts[
                    decision
                ] += 1

                control_stats[
                    control
                ][
                    decision
                ] += 1

                severity_stats[
                    severity
                ][
                    decision
                ] += 1

    pending = (
        total
        - reviewed
    )

    confirmed = decision_counts[
        "CONFIRMED"
    ]

    explainable = decision_counts[
        "EXPLAINABLE"
    ]

    false_positive = decision_counts[
        "FALSE_POSITIVE"
    ]

    insufficient = decision_counts[
        "INSUFFICIENT_EVIDENCE"
    ]

    false_positive_rate = (
        false_positive
        / reviewed
        * 100
        if reviewed
        else 0
    )

    confirmation_rate = (
        confirmed
        / reviewed
        * 100
        if reviewed
        else 0
    )

    evidence_insufficiency_rate = (
        insufficient
        / reviewed
        * 100
        if reviewed
        else 0
    )

    explainable_rate = (
        explainable
        / reviewed
        * 100
        if reviewed
        else 0
    )

    evidence_complete = sum(
        1
        for record in records
        if record.get(
            "evidence_sufficient"
        ) is True
    )

    evidence_completeness = (
        evidence_complete
        / reviewed
        * 100
        if reviewed
        else 0
    )

    # --------------------------------------------------------
    # PILOT GATES
    # --------------------------------------------------------

    gates = {

        "REVIEW_REGISTER_VALID":
            len(
                invalid_records
            ) == 0,

        "REVIEW_COMPLETED":
            total > 0
            and pending == 0,

        "FALSE_POSITIVE_RATE_ACCEPTABLE":
            (
                false_positive_rate
                <= 10
                if reviewed
                else False
            ),

        "CONFIRMATION_RATE_ACCEPTABLE":
            (
                confirmation_rate
                >= 20
                if reviewed
                else False
            ),

        "EVIDENCE_COMPLETENESS_ACCEPTABLE":
            (
                evidence_completeness
                >= 90
                if reviewed
                else False
            ),

        "NO_CRITICAL_REVIEW_DEFECTS":
            len(
                invalid_records
            ) == 0,
    }

    overall_pass = all(
        gates.values()
    )

    status = (
        "GO"
        if overall_pass
        else "NO_GO"
    )

    output = {

        "pilot_version":
            "1.7",

        "timestamp_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "mode":
            "SHADOW",

        "read_only":
            True,

        "production_db_write":
            False,

        "telegram_send":
            False,

        "automated_operational_decision":
            False,

        "data_origin":
            data.get(
                "data_origin",
                "UNKNOWN"
            ),

        "total_review_records":
            total,

        "reviewed_records":
            reviewed,

        "pending_records":
            pending,

        "decision_distribution":
            dict(
                decision_counts
            ),

        "false_positive_rate":
            round(
                false_positive_rate,
                2
            ),

        "confirmation_rate":
            round(
                confirmation_rate,
                2
            ),

        "explainable_rate":
            round(
                explainable_rate,
                2
            ),

        "evidence_insufficiency_rate":
            round(
                evidence_insufficiency_rate,
                2
            ),

        "evidence_completeness":
            round(
                evidence_completeness,
                2
            ),

        "control_statistics":
            {
                key: dict(value)
                for key, value
                in control_stats.items()
            },

        "severity_statistics":
            {
                key: dict(value)
                for key, value
                in severity_stats.items()
            },

        "gates":
            gates,

        "status":
            status,

        "invalid_records":
            invalid_records,
    }

    ANALYTICS.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    lines = []

    lines.append(
        "# A18 KTJ HUMAN REVIEW & PILOT ANALYTICS GATE v1.7"
    )

    lines.append("")

    lines.append(
        "## EXECUTIVE STATUS"
    )

    lines.append("")

    lines.append(
        f"**PILOT DECISION:** {status}"
    )

    lines.append(
        f"**REVIEW GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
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

    lines.append("")

    lines.append(
        "## REVIEW METRICS"
    )

    lines.append("")

    lines.append(
        f"- Total review records: {total}"
    )

    lines.append(
        f"- Reviewed: {reviewed}"
    )

    lines.append(
        f"- Pending: {pending}"
    )

    lines.append(
        f"- Confirmed: {confirmed}"
    )

    lines.append(
        f"- Explainable: {explainable}"
    )

    lines.append(
        f"- False Positive: {false_positive}"
    )

    lines.append(
        f"- Insufficient Evidence: {insufficient}"
    )

    lines.append("")

    lines.append(
        "## RATES"
    )

    lines.append("")

    lines.append(
        f"- False Positive Rate: "
        f"{false_positive_rate:.2f}%"
    )

    lines.append(
        f"- Confirmation Rate: "
        f"{confirmation_rate:.2f}%"
    )

    lines.append(
        f"- Explainable Rate: "
        f"{explainable_rate:.2f}%"
    )

    lines.append(
        f"- Evidence Insufficiency Rate: "
        f"{evidence_insufficiency_rate:.2f}%"
    )

    lines.append(
        f"- Evidence Completeness: "
        f"{evidence_completeness:.2f}%"
    )

    lines.append("")

    lines.append(
        "## GO / NO-GO GATES"
    )

    lines.append("")

    for name, passed in gates.items():

        lines.append(
            f"- "
            f"{'PASS' if passed else 'FAIL'}"
            f" — {name}"
        )

    lines.append("")

    lines.append(
        "## DECISION DISTRIBUTION"
    )

    lines.append("")

    for name, count in decision_counts.items():

        lines.append(
            f"- {name}: {count}"
        )

    lines.append("")

    lines.append(
        "## CONTROL ANALYTICS"
    )

    lines.append("")

    for control in sorted(
        control_stats
    ):

        values = control_stats[
            control
        ]

        lines.append(
            f"### {control}"
        )

        for decision, count in sorted(
            values.items()
        ):

            lines.append(
                f"- {decision}: {count}"
            )

        lines.append("")

    lines.append(
        "## INTERPRETATION"
    )

    lines.append("")

    lines.append(
        "Human review separates detection "
        "from operational interpretation."
    )

    lines.append(
        "A finding is not automatically a violation."
    )

    lines.append(
        "A finding becomes operationally meaningful "
        "only after contextual review."
    )

    lines.append("")

    lines.append(
        "## NEXT STAGE"
    )

    lines.append("")

    if overall_pass:

        lines.append(
            "GO — proceed to the next controlled "
            "read-only pilot stage."
        )

        lines.append(
            "Production activation remains separately blocked."
        )

    else:

        lines.append(
            "NO-GO — continue human review and "
            "resolve failed gates."
        )

        lines.append(
            "Production activation remains BLOCKED."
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

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(
        "HUMAN_REVIEW_GATE:",
        "PASS"
        if overall_pass
        else "FAIL"
    )

    print(
        "PILOT_DECISION:",
        status
    )

    print(
        "TOTAL_RECORDS:",
        total
    )

    print(
        "REVIEWED:",
        reviewed
    )

    print(
        "PENDING:",
        pending
    )

    print(
        "FALSE_POSITIVE_RATE:",
        f"{false_positive_rate:.2f}%"
    )

    print(
        "CONFIRMATION_RATE:",
        f"{confirmation_rate:.2f}%"
    )

    print(
        "EVIDENCE_COMPLETENESS:",
        f"{evidence_completeness:.2f}%"
    )

    print(
        "ANALYTICS:",
        ANALYTICS
    )

    print(
        "REPORT:",
        REPORT
    )


if __name__ == "__main__":
    main()

PY

chmod +x \
  "$SHADOW/human_review_analytics_v1.py"

echo
echo "=== 3. RUN HUMAN REVIEW ANALYTICS ==="

python3 \
  "$SHADOW/human_review_analytics_v1.py"

echo
echo "=== 4. VERIFY ANALYTICS ==="

ls -lh \
  "$SHADOW/manual_review_register.json" \
  "$SHADOW/human_review_analytics.json" \
  "$REPORTS/HUMAN_REVIEW_ANALYTICS_GATE_REPORT.md"

echo
echo "=== 5. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "MODE: SHADOW"
echo "READ_ONLY: TRUE"
echo "DATA_ORIGIN: SYNTHETIC_BASELINE"

echo
echo "============================================================"
echo " A18 KTJ HUMAN REVIEW GATE v1.7 COMPLETE"
echo "============================================================"

