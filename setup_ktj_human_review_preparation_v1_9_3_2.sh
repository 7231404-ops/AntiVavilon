#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

DRAFT="$REAL_REVIEW/approved_operational_findings_draft.json"
PREP="$REAL_REVIEW/human_review_preparation.json"
REPORT="$REPORTS/HUMAN_REVIEW_PREPARATION_REPORT.md"

REVIEWER_ID=""
REVIEWER_ROLE=""

DECISION_001=""
COMMENT_001=""
EVIDENCE_001=""

DECISION_003=""
COMMENT_003=""
EVIDENCE_003=""

echo "============================================================"
echo " A18 KTJ HUMAN REVIEW PREPARATION GATE v1.9.3.2"
echo " REAL OPERATIONAL FINDINGS"
echo " MODE: NON-INTERACTIVE / SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

while [[ $# -gt 0 ]]; do
    case "$1" in

        --reviewer-id)
            REVIEWER_ID="${2:-}"
            shift 2
            ;;

        --reviewer-role)
            REVIEWER_ROLE="${2:-}"
            shift 2
            ;;

        --review-001-decision)
            DECISION_001="${2:-}"
            shift 2
            ;;

        --review-001-comment)
            COMMENT_001="${2:-}"
            shift 2
            ;;

        --review-001-evidence)
            EVIDENCE_001="${2:-}"
            shift 2
            ;;

        --review-003-decision)
            DECISION_003="${2:-}"
            shift 2
            ;;

        --review-003-comment)
            COMMENT_003="${2:-}"
            shift 2
            ;;

        --review-003-evidence)
            EVIDENCE_003="${2:-}"
            shift 2
            ;;

        *)
            echo "UNKNOWN_ARGUMENT: $1"
            exit 1
            ;;

    esac
done

echo
echo "=== 1. VERIFY FORENSIC DRAFT ==="

if [ ! -f "$DRAFT" ]; then
    echo "DRAFT_NOT_FOUND: $DRAFT"
    exit 1
fi

echo "DRAFT_FOUND: $DRAFT"

echo
echo "=== 2. VERIFY REVIEWER ==="

if [ -z "$REVIEWER_ID" ]; then
    echo "ERROR: REVIEWER_ID_REQUIRED"
    exit 1
fi

if [ -z "$REVIEWER_ROLE" ]; then
    echo "ERROR: REVIEWER_ROLE_REQUIRED"
    exit 1
fi

echo "REVIEWER_ID: $REVIEWER_ID"
echo "REVIEWER_ROLE: $REVIEWER_ROLE"

echo
echo "=== 3. VERIFY REVIEW INPUTS ==="

python3 - \
    "$DRAFT" \
    "$REVIEWER_ID" \
    "$REVIEWER_ROLE" \
    "$DECISION_001" \
    "$COMMENT_001" \
    "$EVIDENCE_001" \
    "$DECISION_003" \
    "$COMMENT_003" \
    "$EVIDENCE_003" \
    "$PREP" \
    "$REPORT" <<'PY'

import json
import sys
from pathlib import Path
from datetime import datetime, timezone

(
    draft_path,
    reviewer_id,
    reviewer_role,
    decision_001,
    comment_001,
    evidence_001,
    decision_003,
    comment_003,
    evidence_003,
    prep_path,
    report_path,
) = sys.argv[1:]

draft_path = Path(draft_path)
prep_path = Path(prep_path)
report_path = Path(report_path)

allowed_decisions = {
    "CONFIRM",
    "REJECT",
    "NEED_MORE_EVIDENCE",
}

draft = json.loads(
    draft_path.read_text(
        encoding="utf-8"
    )
)

records = draft.get(
    "records",
    []
)

if not records:
    print("ERROR: NO_FINDINGS")
    sys.exit(1)

print("DATASET_STATUS:", draft.get("dataset_status"))
print("DATA_ORIGIN:", draft.get("data_origin"))
print("RECORDS:", len(records))

print()
print("=== AVAILABLE FINDINGS ===")

for record in records:
    print(
        record.get("review_id"),
        "|",
        record.get("case_id"),
        "|",
        record.get("severity"),
    )

reviews_input = {
    "REVIEW-001": {
        "decision": decision_001,
        "comment": comment_001,
        "evidence": evidence_001,
    },
    "REVIEW-003": {
        "decision": decision_003,
        "comment": comment_003,
        "evidence": evidence_003,
    },
}

review_results = []

for record in records:

    review_id = record.get(
        "review_id"
    )

    if review_id not in reviews_input:
        print(
            "ERROR: NO_REVIEW_INPUT_FOR:",
            review_id
        )
        sys.exit(1)

    review = reviews_input[
        review_id
    ]

    decision = review["decision"].strip().upper()
    comment = review["comment"].strip()
    evidence = review["evidence"].strip()

    if decision not in allowed_decisions:
        print(
            "ERROR: INVALID_DECISION:",
            review_id,
            decision
        )
        sys.exit(1)

    if not comment:
        print(
            "ERROR: EMPTY_COMMENT:",
            review_id
        )
        sys.exit(1)

    if not evidence:
        print(
            "ERROR: EMPTY_EVIDENCE_ASSESSMENT:",
            review_id
        )
        sys.exit(1)

    review_results.append({

        "review_id":
            review_id,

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

        "finding_text":
            record.get(
                "finding_text"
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
            evidence,

        "reviewed_at":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "source_dataset":
            str(
                draft_path
            ),

        "review_status":
            "HUMAN_REVIEW_CAPTURED",

        "approval_status":
            "NOT_APPROVED",

        "production_authorization":
            False,
    })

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

output = {

    "review_preparation_version":
        "1.9.3.2",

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
        datetime.now(
            timezone.utc
        ).isoformat(),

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
        False,
}

prep_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

lines = []

lines.append(
    "# A18 KTJ HUMAN REVIEW PREPARATION GATE v1.9.3.2"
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
    "**MODE:** NON-INTERACTIVE / SHADOW / READ_ONLY / NO SEND"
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

for item in review_results:

    lines.append(
        f"### {item['review_id']}"
    )

    lines.append("")

    lines.append(
        f"- Case ID: {item['case_id']}"
    )

    lines.append(
        f"- Decision: {item['reviewer_decision']}"
    )

    lines.append(
        f"- Comment: {item['reviewer_comment']}"
    )

    lines.append(
        f"- Evidence assessment: "
        f"{item['evidence_assessment']}"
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
    "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
)

lines.append(
    "PRODUCTION_AUTHORIZATION: BLOCKED"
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
    len(review_results)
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
    "APPROVED_OPERATIONAL_DATASET:",
    "NOT_CREATED"
)

print(
    "PRODUCTION_AUTHORIZATION:",
    "BLOCKED"
)

PY

echo
echo "=== 4. VERIFY ARTIFACTS ==="

ls -lh \
    "$PREP" \
    "$REPORT"

echo
echo "=== 5. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ HUMAN REVIEW PREPARATION v1.9.3.2 COMPLETE"
echo "============================================================"

