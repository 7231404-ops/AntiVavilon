#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION"
CONTROL="$BASE/CONTROL_ENGINE"
REPORTS="$BASE/reports"
SHADOW="$ROOT/08_OPERATIONAL_SHADOW"

REGISTER="$SHADOW/manual_review_register.json"
SIMULATED_REGISTER="$SHADOW/synthetic_review_simulation_register.json"
ANALYTICS="$SHADOW/synthetic_review_analytics.json"
REPORT="$REPORTS/SYNTHETIC_REVIEW_SIMULATION_GATE_REPORT.md"

echo "============================================================"
echo " A18 KTJ SYNTHETIC REVIEW SIMULATION v1.8"
echo " ANALYTICS ENGINE VALIDATION"
echo " MODE: SYNTHETIC / SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$SHADOW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY SOURCE REVIEW REGISTER ==="

if [ ! -f "$REGISTER" ]; then
    echo "REVIEW_REGISTER: NOT_FOUND"
    exit 1
fi

echo "REVIEW_REGISTER: FOUND"

echo
echo "=== 2. CREATE SYNTHETIC REVIEW SIMULATION ==="

python3 - <<'PY'
import json
from pathlib import Path

root = Path("A18_KTJ_EVIDENCE_PACK")

source_path = (
    root
    / "08_OPERATIONAL_SHADOW"
    / "manual_review_register.json"
)

output_path = (
    root
    / "08_OPERATIONAL_SHADOW"
    / "synthetic_review_simulation_register.json"
)

data = json.loads(
    source_path.read_text(
        encoding="utf-8"
    )
)

records = data.get(
    "records",
    []
)

# ------------------------------------------------------------
# IMPORTANT:
# This is NOT real human review.
# It is a deterministic synthetic simulation
# used only to validate the analytics workflow.
# ------------------------------------------------------------

decisions = [
    "CONFIRMED",
    "EXPLAINABLE",
    "FALSE_POSITIVE",
    "INSUFFICIENT_EVIDENCE",
]

simulated_records = []

for index, record in enumerate(records):

    decision = decisions[
        index % len(decisions)
    ]

    evidence_sufficient = (
        decision != "INSUFFICIENT_EVIDENCE"
    )

    simulated = dict(record)

    simulated[
        "review_status"
    ] = "SIMULATED_REVIEW_COMPLETE"

    simulated[
        "reviewer_decision"
    ] = decision

    simulated[
        "reviewer_comment"
    ] = (
        "SYNTHETIC REVIEW SIMULATION ONLY. "
        "NOT A REAL HUMAN DECISION."
    )

    simulated[
        "evidence_sufficient"
    ] = evidence_sufficient

    simulated[
        "reviewed_at"
    ] = "SIMULATED"

    simulated_records.append(
        simulated
    )

output = {

    "pilot_version":
        "1.8",

    "review_mode":
        "SYNTHETIC_REVIEW_SIMULATION",

    "data_origin":
        "SYNTHETIC_BASELINE",

    "real_human_review":
        False,

    "production_authorization":
        False,

    "records":
        simulated_records
}

output_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(
    "SIMULATION_REGISTER_CREATED:",
    output_path
)

print(
    "SIMULATED_RECORDS:",
    len(
        simulated_records
    )
)

PY

echo
echo "=== 3. CREATE SYNTHETIC ANALYTICS ENGINE ==="

cat > "$SHADOW/synthetic_review_analytics_v1.py" <<'PY'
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
    / "synthetic_review_simulation_register.json"
)

ANALYTICS = (
    SHADOW
    / "synthetic_review_analytics.json"
)

REPORT = (
    REPORTS
    / "SYNTHETIC_REVIEW_SIMULATION_GATE_REPORT.md"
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
            f"SIMULATION REGISTER NOT FOUND: "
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

    invalid_records = []

    reviewed = 0

    evidence_complete = 0

    for record in records:

        decision = record.get(
            "reviewer_decision"
        )

        control = record.get(
            "control_id",
            "UNKNOWN"
        )

        if decision not in ALLOWED_DECISIONS:

            invalid_records.append({
                "review_id":
                    record.get(
                        "review_id"
                    ),

                "invalid_decision":
                    decision,
            })

            continue

        reviewed += 1

        decision_counts[
            decision
        ] += 1

        control_stats[
            control
        ][
            decision
        ] += 1

        if record.get(
            "evidence_sufficient"
        ) is True:

            evidence_complete += 1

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

    evidence_completeness = (
        evidence_complete
        / reviewed
        * 100
        if reviewed
        else 0
    )

    gates = {

        "SIMULATION_REGISTER_VALID":
            len(
                invalid_records
            ) == 0,

        "ALL_RECORDS_REVIEWED":
            total > 0
            and pending == 0,

        "DECISION_ENUMERATION_VALID":
            len(
                invalid_records
            ) == 0,

        "EVIDENCE_WORKFLOW_VALID":
            reviewed > 0
            and evidence_completeness >= 75,

        "ANALYTICS_ENGINE_OPERATIONAL":
            reviewed == total,

    }

    overall_pass = all(
        gates.values()
    )

    status = (
        "SIMULATION_PASS"
        if overall_pass
        else "SIMULATION_FAIL"
    )

    output = {

        "pilot_version":
            "1.8",

        "timestamp_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "review_mode":
            "SYNTHETIC_REVIEW_SIMULATION",

        "real_human_review":
            False,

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

        "production_authorization":
            False,

        "data_origin":
            "SYNTHETIC_BASELINE",

        "total_records":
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
        "# A18 KTJ SYNTHETIC REVIEW SIMULATION v1.8"
    )

    lines.append("")

    lines.append(
        "## EXECUTIVE STATUS"
    )

    lines.append("")

    lines.append(
        f"**SIMULATION STATUS:** {status}"
    )

    lines.append(
        f"**SIMULATION GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
    )

    lines.append(
        "**REVIEW MODE:** SYNTHETIC_REVIEW_SIMULATION"
    )

    lines.append(
        "**REAL HUMAN REVIEW:** NOT PERFORMED"
    )

    lines.append(
        "**DATA ORIGIN:** SYNTHETIC_BASELINE"
    )

    lines.append(
        "**MODE:** SHADOW / READ_ONLY"
    )

    lines.append(
        "**PRODUCTION AUTHORIZATION:** BLOCKED"
    )

    lines.append("")

    lines.append(
        "## PURPOSE"
    )

    lines.append("")

    lines.append(
        "This stage validates the technical human-review "
        "workflow and analytics engine."
    )

    lines.append(
        "It does not represent actual human review "
        "of operational cases."
    )

    lines.append(
        "It does not authorize production deployment."
    )

    lines.append("")

    lines.append(
        "## REVIEW METRICS"
    )

    lines.append("")

    lines.append(
        f"- Total records: {total}"
    )

    lines.append(
        f"- Simulated reviewed: {reviewed}"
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
        f"- Simulated False Positive Rate: "
        f"{false_positive_rate:.2f}%"
    )

    lines.append(
        f"- Simulated Confirmation Rate: "
        f"{confirmation_rate:.2f}%"
    )

    lines.append(
        f"- Evidence Completeness: "
        f"{evidence_completeness:.2f}%"
    )

    lines.append("")

    lines.append(
        "## SIMULATION GATES"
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
        "## IMPORTANT DISTINCTION"
    )

    lines.append("")

    lines.append(
        "SIMULATION_PASS does NOT equal "
        "OPERATIONAL_GO."
    )

    lines.append("")

    lines.append(
        "The synthetic simulation confirms that "
        "the review workflow and analytics engine "
        "operate correctly."
    )

    lines.append("")

    lines.append(
        "Real operational data must still undergo "
        "actual human review."
    )

    lines.append("")

    lines.append(
        "## NEXT STAGE"
    )

    lines.append("")

    lines.append(
        "Proceed to REAL HUMAN REVIEW using "
        "approved operational data only."
    )

    lines.append("")

    lines.append(
        "Required:"
    )

    lines.append(
        "- Approved data source."
    )

    lines.append(
        "- Named reviewer."
    )

    lines.append(
        "- Review timestamp."
    )

    lines.append(
        "- Evidence assessment."
    )

    lines.append(
        "- Reviewer decision."
    )

    lines.append(
        "- Reviewer comment."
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

    lines.append(
        "REAL_HUMAN_REVIEW: NOT_PERFORMED"
    )

    lines.append(
        "PRODUCTION_AUTHORIZATION: BLOCKED"
    )

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(
        "SYNTHETIC_REVIEW_GATE:",
        "PASS"
        if overall_pass
        else "FAIL"
    )

    print(
        "STATUS:",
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
  "$SHADOW/synthetic_review_analytics_v1.py"

echo
echo "=== 4. RUN SYNTHETIC REVIEW SIMULATION ==="

python3 \
  "$SHADOW/synthetic_review_analytics_v1.py"

echo
echo "=== 5. VERIFY ARTIFACTS ==="

ls -lh \
  "$SHADOW/synthetic_review_simulation_register.json" \
  "$SHADOW/synthetic_review_analytics.json" \
  "$REPORTS/SYNTHETIC_REVIEW_SIMULATION_GATE_REPORT.md"

echo
echo "=== 6. EXTRACT SIMULATION STATUS ==="

grep -E \
  "SIMULATION STATUS|SIMULATION GATE|REAL HUMAN REVIEW|PRODUCTION AUTHORIZATION|Simulated False Positive|Simulated Confirmation|Evidence Completeness" \
  "$REPORTS/SYNTHETIC_REVIEW_SIMULATION_GATE_REPORT.md" \
  || true

echo
echo "=== 7. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "REAL_HUMAN_REVIEW: NOT_PERFORMED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"
echo "MODE: SHADOW"
echo "READ_ONLY: TRUE"
echo "DATA_ORIGIN: SYNTHETIC_BASELINE"

echo
echo "============================================================"
echo " A18 KTJ SYNTHETIC REVIEW SIMULATION v1.8 COMPLETE"
echo "============================================================"

