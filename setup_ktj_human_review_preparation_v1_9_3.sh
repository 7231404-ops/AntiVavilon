#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

DRAFT="$REAL_REVIEW/approved_operational_findings_draft.json"
PREP="$REAL_REVIEW/human_review_preparation.json"
REPORT="$REPORTS/HUMAN_REVIEW_PREPARATION_REPORT.md"

echo "============================================================"
echo " A18 KTJ HUMAN REVIEW PREPARATION GATE v1.9.3"
echo " REAL OPERATIONAL FINDINGS"
echo " MODE: MANUAL REVIEW / SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY FORENSIC DRAFT ==="

if [ ! -f "$DRAFT" ]; then
    echo "DRAFT_NOT_FOUND: $DRAFT"
    exit 1
fi

echo "DRAFT_FOUND: $DRAFT"

echo
echo "=== 2. START HUMAN REVIEW PREPARATION ==="

python3 - "$DRAFT" "$PREP" "$REPORT" <<'PY'
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

draft_path = Path(sys.argv[1])
prep_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

draft = json.loads(
    draft_path.read_text(
        encoding="utf-8"
    )
)

records = draft.get(
    "records",
    []
)

print()
print("============================================================")
print(" A18 KTJ MANUAL FINDING REVIEW")
print("============================================================")
print()
print("IMPORTANT:")
print("This is a REAL HUMAN REVIEW PREPARATION step.")
print("Your decision will be recorded as reviewer input.")
print("This does NOT create an approved operational dataset.")
print("This does NOT authorize production.")
print("This does NOT send Telegram.")
print()

reviewer_id = input(
    "Enter reviewer ID: "
).strip()

if not reviewer_id:
    print("ERROR: reviewer ID is required")
    sys.exit(1)

reviewer_role = input(
    "Enter reviewer role/title: "
).strip()

if not reviewer_role:
    print("ERROR: reviewer role/title is required")
    sys.exit(1)

reviewed_at = datetime.now(
    timezone.utc
).isoformat()

review_results = []

allowed_decisions = {
    "CONFIRM",
    "REJECT",
    "NEED_MORE_EVIDENCE",
}

for index, record in enumerate(records, 1):

    print()
    print("------------------------------------------------------------")
    print(f"FINDING {index} OF {len(records)}")
    print("------------------------------------------------------------")

    print(
        "Review ID:",
        record.get("review_id")
    )

    print(
        "Case ID:",
        record.get("case_id")
    )

    print(
        "Control ID:",
        record.get("control_id")
    )

    print(
        "Severity:",
        record.get("severity")
    )

    print(
        "Finding:",
        record.get("finding_text")
    )

    print(
        "Evidence reference:",
        record.get("evidence_reference")
    )

    print()

    source_record = record.get(
        "source_record",
        {}
    )

    print("SOURCE DATA:")

    for key, value in source_record.items():
        print(
            f"  {key}: {value}"
        )

    print()

    metrics = record.get(
        "derived_metrics",
        {}
    )

    print("DERIVED METRICS:")

    print(
        "  Actual consumption kg:",
        metrics.get(
            "actual_consumption_kg"
        )
    )

    print(
        "  Norm consumption kg:",
        metrics.get(
            "norm_consumption_kg"
        )
    )

    print(
        "  Deviation kg:",
        metrics.get(
            "deviation_kg"
        )
    )

    print(
        "  Deviation percent:",
        metrics.get(
            "deviation_percent"
        )
    )

    print()

    print(
        "Available decisions:"
    )

    print(
        "  CONFIRM"
    )

    print(
        "  REJECT"
    )

    print(
        "  NEED_MORE_EVIDENCE"
    )

    while True:

        decision = input(
            "Reviewer decision: "
        ).strip().upper()

        if decision in allowed_decisions:
            break

        print(
            "INVALID DECISION."
        )

        print(
            "Use: CONFIRM, REJECT, or NEED_MORE_EVIDENCE"
        )

    comment = input(
        "Reviewer comment: "
    ).strip()

    if not comment:
        print(
            "ERROR: reviewer comment is required"
        )
        sys.exit(1)

    evidence_assessment = input(
        "Evidence assessment: "
    ).strip()

    if not evidence_assessment:
        print(
            "ERROR: evidence assessment is required"
        )
        sys.exit(1)

    review_results.append({

        "review_id":
            record.get(
                "review_id"
            ),

        "case_id":
            record.get(
                "case_id"
            ),

        "control_id":
            record.get(
                "control_id"
            ),

        "severity":
            record.get(
                "severity"
            ),

        "evidence_reference":
            record.get(
                "evidence_reference"
            ),

        "reviewer_id":
            reviewer_id,

        "reviewer_role":
            reviewer_role,

        "reviewer_decision":
            decision,

        "reviewer_comment":
            comment,

        "evidence_assessment":
            evidence_assessment,

        "reviewed_at":
            reviewed_at,

        "source_dataset":
            str(
                draft_path
            ),

        "review_status":
            "HUMAN_REVIEW_CAPTURED",

        "approval_status":
            "NOT_APPROVED",

        "production_authorization":
            False
    })

output = {

    "review_preparation_version":
        "1.9.3",

    "review_mode":
        "REAL_HUMAN_REVIEW_PREPARATION",

    "data_origin":
        "OPERATIONAL_SOURCE_DRAFT",

    "source_dataset":
        str(
            draft_path
        ),

    "reviewer_id":
        reviewer_id,

    "reviewer_role":
        reviewer_role,

    "reviewed_at":
        reviewed_at,

    "reviewed_records":
        len(
            review_results
        ),

    "review_results":
        review_results,

    "approval_status":
        "NOT_APPROVED",

    "approved_operational_dataset_created":
        False,

    "real_human_review_completed":
        True,

    "production_authorization":
        False,

    "production_db_write":
        False,

    "telegram_send":
        False,

    "automated_operational_decision":
        False
}

prep_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

decision_counts = {}

for item in review_results:

    decision = item[
        "reviewer_decision"
    ]

    decision_counts[
        decision
    ] = (
        decision_counts.get(
            decision,
            0
        )
        + 1
    )

lines = []

lines.append(
    "# A18 KTJ HUMAN REVIEW PREPARATION GATE v1.9.3"
)

lines.append("")

lines.append(
    "## REVIEW STATUS"
)

lines.append("")

lines.append(
    "**REAL HUMAN REVIEW:** COMPLETED"
)

lines.append(
    "**APPROVAL STATUS:** NOT_APPROVED"
)

lines.append(
    "**APPROVED OPERATIONAL DATASET:** NOT_CREATED"
)

lines.append(
    "**PRODUCTION AUTHORIZATION:** BLOCKED"
)

lines.append(
    "**MODE:** SHADOW / READ_ONLY / NO SEND"
)

lines.append("")

lines.append(
    "## REVIEWER"
)

lines.append("")

lines.append(
    f"- Reviewer ID: {reviewer_id}"
)

lines.append(
    f"- Reviewer role: {reviewer_role}"
)

lines.append(
    f"- Review timestamp UTC: {reviewed_at}"
)

lines.append("")

lines.append(
    "## REVIEWED FINDINGS"
)

lines.append("")

lines.append(
    f"- Total reviewed: {len(review_results)}"
)

for decision, count in sorted(
    decision_counts.items()
):

    lines.append(
        f"- {decision}: {count}"
    )

lines.append("")

lines.append(
    "## IMPORTANT DISTINCTION"
)

lines.append("")

lines.append(
    "Human review has been captured."
)

lines.append(
    "This does NOT constitute formal operational approval."
)

lines.append(
    "The approved_operational_findings.json dataset "
    "has NOT been created."
)

lines.append(
    "Production authorization remains BLOCKED."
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
    "PRODUCTION_AUTHORIZATION: BLOCKED"
)

lines.append("")

lines.append(
    "## NEXT STEP"
)

lines.append("")

lines.append(
    "If the operational owner formally approves the reviewed findings, "
    "create the approved operational dataset separately."
)

lines.append(
    "Approval must include an authorized approver "
    "and a real approval reference."
)

lines.append(
    "Do not fabricate approval metadata."
)

report_path.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print()
print("============================================================")
print(" HUMAN REVIEW PREPARATION COMPLETE")
print("============================================================")
print(
    "REVIEWER:",
    reviewer_id
)
print(
    "ROLE:",
    reviewer_role
)
print(
    "REVIEWED_RECORDS:",
    len(
        review_results
    )
)

for decision, count in sorted(
    decision_counts.items()
):

    print(
        f"{decision}:",
        count
    )

print(
    "REVIEW_PREPARATION:",
    prep_path
)

print(
    "REPORT:",
    report_path
)

print(
    "APPROVAL_STATUS:",
    "NOT_APPROVED"
)

print(
    "PRODUCTION_AUTHORIZATION:",
    "BLOCKED"
)

PY

echo
echo "=== 3. VERIFY ARTIFACTS ==="

ls -lh \
  "$PREP" \
  "$REPORT"

echo
echo "=== 4. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ HUMAN REVIEW PREPARATION v1.9.3 COMPLETE"
echo " APPROVAL STATUS: NOT_APPROVED"
echo "============================================================"

