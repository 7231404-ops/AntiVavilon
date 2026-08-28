#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

REGISTER="$REAL_REVIEW/evidence_completion_register.json"
VERIFICATION="$REAL_REVIEW/evidence_verification_register.json"
REPORT="$REPORTS/EVIDENCE_COLLECTION_VERIFICATION_REPORT.md"

echo "============================================================"
echo " A18 KTJ EVIDENCE COLLECTION & VERIFICATION GATE v1.9.5"
echo " REAL OPERATIONAL FINDINGS"
echo " MODE: NON-INTERACTIVE / READ_ONLY / SHADOW / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY EVIDENCE COMPLETION REGISTER ==="

if [ ! -f "$REGISTER" ]; then
    echo "REGISTER_NOT_FOUND: $REGISTER"
    exit 1
fi

echo "REGISTER_FOUND: $REGISTER"

echo
echo "=== 2. VERIFY VERIFICATION INPUTS ==="

python3 - "$REGISTER" "$VERIFICATION" "$REPORT" <<'PY'
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

register_path = Path(sys.argv[1])
verification_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

register = json.loads(
    register_path.read_text(
        encoding="utf-8"
    )
)

completion_items = register.get(
    "completion_items",
    []
)

if not completion_items:
    print("ERROR: NO_EVIDENCE_COMPLETION_ITEMS")
    sys.exit(1)

print()
print("============================================================")
print(" A18 KTJ EVIDENCE VERIFICATION PREPARATION")
print("============================================================")

print(
    "SOURCE_REGISTER:",
    register_path
)

print(
    "RECORDS_REQUIRING_EVIDENCE:",
    len(completion_items)
)

print()

verification_records = []

for item in completion_items:

    review_id = item.get(
        "review_id"
    )

    case_id = item.get(
        "case_id"
    )

    print("------------------------------------------------------------")
    print(
        "REVIEW_ID:",
        review_id
    )

    print(
        "CASE_ID:",
        case_id
    )

    print(
        "CURRENT_STATUS:",
        item.get(
            "completion_status"
        )
    )

    evidence_records = []

    for evidence in item.get(
        "required_evidence",
        []
    ):

        evidence_type = evidence.get(
            "evidence_type"
        )

        evidence_records.append({

            "evidence_type":
                evidence_type,

            "description":
                evidence.get(
                    "description"
                ),

            "document_reference":
                None,

            "document_source":
                None,

            "document_date":
                None,

            "verification_status":
                "NOT_VERIFIED",

            "verified_by":
                None,

            "verified_at":
                None,

            "verification_comment":
                None
        })

        print(
            "EVIDENCE:",
            evidence_type,
            "| STATUS: NOT_VERIFIED"
        )

    verification_records.append({

        "review_id":
            review_id,

        "case_id":
            case_id,

        "control_id":
            item.get(
                "control_id"
            ),

        "severity":
            item.get(
                "severity"
            ),

        "reviewer_decision":
            item.get(
                "reviewer_decision"
            ),

        "verification_status":
            "EVIDENCE_PENDING",

        "required_evidence":
            evidence_records,

        "all_required_evidence_verified":
            False,

        "formal_approval_allowed":
            False,

        "production_authorization":
            False
    })

output = {

    "evidence_verification_version":
        "1.9.5",

    "gate_name":
        "A18_KTJ_EVIDENCE_COLLECTION_VERIFICATION_GATE",

    "mode":
        "NON_INTERACTIVE_READ_ONLY_SHADOW_NO_SEND",

    "source_register":
        str(register_path),

    "reviewer_id":
        register.get(
            "reviewer_id"
        ),

    "reviewer_role":
        register.get(
            "reviewer_role"
        ),

    "created_at":
        datetime.now(
            timezone.utc
        ).isoformat(),

    "verification_records":
        verification_records,

    "verification_summary": {

        "total_cases":
            len(
                verification_records
            ),

        "total_required_evidence":
            sum(
                len(
                    item.get(
                        "required_evidence",
                        []
                    )
                )
                for item in verification_records
            ),

        "verified":
            0,

        "rejected":
            0,

        "not_verified":
            sum(
                len(
                    item.get(
                        "required_evidence",
                        []
                    )
                )
                for item in verification_records
            )
    },

    "formal_approval_status":
        "BLOCKED",

    "approved_operational_dataset_created":
        False,

    "production_authorization":
        False,

    "production_db_write":
        False,

    "telegram_send":
        False,

    "automated_operational_decision":
        False
}

verification_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

lines = []

lines.append(
    "# A18 KTJ EVIDENCE COLLECTION & VERIFICATION GATE v1.9.5"
)

lines.append("")

lines.append(
    "## GATE STATUS"
)

lines.append("")

lines.append(
    "**MODE:** NON-INTERACTIVE / READ_ONLY / SHADOW / NO SEND"
)

lines.append(
    "**FORMAL APPROVAL:** BLOCKED"
)

lines.append(
    "**APPROVED OPERATIONAL DATASET:** NOT_CREATED"
)

lines.append(
    "**PRODUCTION AUTHORIZATION:** BLOCKED"
)

lines.append("")

lines.append(
    "## SOURCE"
)

lines.append("")

lines.append(
    f"- Evidence completion register: `{register_path}`"
)

lines.append(
    f"- Reviewer ID: `{register.get('reviewer_id')}`"
)

lines.append(
    f"- Reviewer role: `{register.get('reviewer_role')}`"
)

lines.append("")

lines.append(
    "## CASES"
)

lines.append("")

for item in verification_records:

    lines.append(
        f"### {item['review_id']} — {item['case_id']}"
    )

    lines.append("")

    lines.append(
        f"- Severity: {item.get('severity')}"
    )

    lines.append(
        f"- Human review decision: {item.get('reviewer_decision')}"
    )

    lines.append(
        "- Verification status: EVIDENCE_PENDING"
    )

    lines.append("")

    lines.append(
        "**Required evidence:**"
    )

    lines.append("")

    for evidence in item["required_evidence"]:

        lines.append(
            f"- `{evidence['evidence_type']}`"
        )

        lines.append(
            f"  - Description: {evidence['description']}"
        )

        lines.append(
            "  - Document reference: NOT_REGISTERED"
        )

        lines.append(
            "  - Verification status: NOT_VERIFIED"
        )

        lines.append(
            "  - Verified by: NOT_REGISTERED"
        )

        lines.append("")

lines.append(
    "## VERIFICATION RULE"
)

lines.append("")

lines.append(
    "Evidence is never considered verified automatically."
)

lines.append(
    "Each evidence item must be independently checked by an authorized reviewer."
)

lines.append(
    "The verification record must contain a document reference, source, reviewer identity, timestamp, and verification comment."
)

lines.append(
    "REJECTED evidence does not satisfy the requirement."
)

lines.append(
    "NOT_VERIFIED evidence does not satisfy the requirement."
)

lines.append(
    "All required evidence must be VERIFIED before the case can proceed to a formal approval review."
)

lines.append("")

lines.append(
    "## CURRENT RESULT"
)

lines.append("")

lines.append(
    f"- Cases requiring evidence: {len(verification_records)}"
)

lines.append(
    f"- Required evidence items: {output['verification_summary']['total_required_evidence']}"
)

lines.append(
    "- Verified: 0"
)

lines.append(
    "- Rejected: 0"
)

lines.append(
    f"- Not verified: {output['verification_summary']['not_verified']}"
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
    "FORMAL_APPROVAL: BLOCKED"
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
print(" EVIDENCE COLLECTION & VERIFICATION PREPARATION COMPLETE")
print("============================================================")

print(
    "CASES:",
    len(verification_records)
)

print(
    "REQUIRED_EVIDENCE:",
    output["verification_summary"]["total_required_evidence"]
)

print(
    "VERIFIED:",
    0
)

print(
    "REJECTED:",
    0
)

print(
    "NOT_VERIFIED:",
    output["verification_summary"]["not_verified"]
)

print(
    "VERIFICATION_REGISTER:",
    verification_path
)

print(
    "REPORT:",
    report_path
)

print(
    "FORMAL_APPROVAL:",
    "BLOCKED"
)

print(
    "PRODUCTION_AUTHORIZATION:",
    "BLOCKED"
)

PY

echo
echo "=== 3. VERIFY ARTIFACTS ==="

ls -lh \
  "$VERIFICATION" \
  "$REPORT"

echo
echo "=== 4. VERIFICATION REGISTER SUMMARY ==="

python3 - "$VERIFICATION" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])

data = json.loads(
    path.read_text(
        encoding="utf-8"
    )
)

print(
    "VERSION:",
    data.get(
        "evidence_verification_version"
    )
)

summary = data.get(
    "verification_summary",
    {}
)

print(
    "TOTAL_CASES:",
    summary.get(
        "total_cases"
    )
)

print(
    "TOTAL_REQUIRED_EVIDENCE:",
    summary.get(
        "total_required_evidence"
    )
)

print(
    "VERIFIED:",
    summary.get(
        "verified"
    )
)

print(
    "REJECTED:",
    summary.get(
        "rejected"
    )
)

print(
    "NOT_VERIFIED:",
    summary.get(
        "not_verified"
    )
)

for item in data.get(
    "verification_records",
    []
):

    print()

    print(
        "REVIEW_ID:",
        item.get(
            "review_id"
        )
    )

    print(
        "CASE_ID:",
        item.get(
            "case_id"
        )
    )

    print(
        "VERIFICATION_STATUS:",
        item.get(
            "verification_status"
        )
    )

    for evidence in item.get(
        "required_evidence",
        []
    ):

        print(
            "EVIDENCE:",
            evidence.get(
                "evidence_type"
            ),
            "|",
            evidence.get(
                "verification_status"
            )
        )

print()

print(
    "FORMAL_APPROVAL:",
    data.get(
        "formal_approval_status"
    )
)

print(
    "PRODUCTION_AUTHORIZATION:",
    data.get(
        "production_authorization"
    )
)

PY

echo
echo "=== FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
echo "FORMAL_APPROVAL: BLOCKED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ EVIDENCE COLLECTION & VERIFICATION v1.9.5 COMPLETE"
echo " STATUS: EVIDENCE_PENDING"
echo "============================================================"

