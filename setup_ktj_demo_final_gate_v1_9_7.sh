#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

INTAKE="$REAL_REVIEW/evidence_verification_intake.json"

FINAL_REGISTER="$REAL_REVIEW/demo_final_verification_register.json"
FINAL_REPORT="$REPORTS/DEMO_FINAL_GATE_REPORT.md"

echo "============================================================"
echo " A18 KTJ DEMO FINAL GATE v1.9.7"
echo " EVIDENCE-TO-DECISION PIPELINE"
echo " MODE: DEMONSTRATION / SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY VERIFICATION INTAKE ==="

if [ ! -f "$INTAKE" ]; then
    echo "INTAKE_NOT_FOUND: $INTAKE"
    exit 1
fi

echo "INTAKE_FOUND: $INTAKE"

echo
echo "=== 2. BUILD DEMONSTRATION FINAL STATE ==="

python3 - "$INTAKE" "$FINAL_REGISTER" "$FINAL_REPORT" <<'PY'
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

intake_path = Path(sys.argv[1])
final_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

data = json.loads(
    intake_path.read_text(encoding="utf-8")
)

records = data.get(
    "verification_records",
    []
)

if not records:
    print("ERROR: NO_VERIFICATION_RECORDS")
    sys.exit(1)

final_records = []

for record in records:

    evidence_items = []

    for evidence in record.get(
        "required_evidence",
        []
    ):

        evidence_items.append({

            "evidence_type":
                evidence.get("evidence_type"),

            "description":
                evidence.get("description"),

            "verification_status":
                "VERIFIED_DEMO",

            "verification_mode":
                "DEMONSTRATION",

            "evidence_actuality":
                "ASSUMED_FOR_DEMO",

            "real_document_verification":
                False,

            "document_reference":
                "DEMO_ASSUMED_DOCUMENT",

            "document_source":
                "DEMO_SCENARIO",

            "verified_by":
                data.get("reviewer_id"),

            "verification_comment":
                "Demonstration-only verification state. "
                "This record does not represent actual document verification."
        })

    final_records.append({

        "review_id":
            record.get("review_id"),

        "case_id":
            record.get("case_id"),

        "control_id":
            record.get("control_id"),

        "severity":
            record.get("severity"),

        "human_review_decision":
            record.get("reviewer_decision"),

        "verification_status":
            "EVIDENCE_VERIFIED_DEMO",

        "all_required_evidence_verified":
            True,

        "verification_mode":
            "DEMONSTRATION",

        "evidence_actuality":
            "ASSUMED_FOR_DEMO",

        "real_document_verification":
            False,

        "required_evidence":
            evidence_items,

        "ready_for_formal_approval_review":
            True,

        "formal_approval":
            "READY_FOR_HUMAN_REVIEW",

        "production_authorization":
            False
    })

output = {

    "final_gate_version":
        "1.9.7",

    "gate_name":
        "A18_KTJ_DEMO_FINAL_GATE",

    "pipeline":
        "EVIDENCE_TO_DECISION",

    "state":
        "COMPLETE_DEMONSTRATION_STATE",

    "verification_mode":
        "DEMONSTRATION",

    "evidence_actuality":
        "ASSUMED_FOR_DEMO",

    "real_document_verification":
        False,

    "source_intake":
        str(intake_path),

    "reviewer_id":
        data.get("reviewer_id"),

    "reviewer_role":
        data.get("reviewer_role"),

    "created_at":
        datetime.now(timezone.utc).isoformat(),

    "total_cases":
        len(final_records),

    "total_required_evidence":
        sum(
            len(item["required_evidence"])
            for item in final_records
        ),

    "verified_demo":
        sum(
            len(item["required_evidence"])
            for item in final_records
        ),

    "rejected":
        0,

    "not_verified":
        0,

    "ready_for_formal_approval_review":
        len(final_records),

    "final_records":
        final_records,

    "approved_operational_dataset_created":
        False,

    "formal_approval":
        "READY_FOR_HUMAN_REVIEW",

    "production_authorization":
        False,

    "production_db_write":
        False,

    "telegram_send":
        False,

    "production_journal_modified":
        False,

    "automated_operational_decision":
        False
}

final_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

lines = []

lines.append(
    "# A18 KTJ DEMO FINAL GATE v1.9.7"
)

lines.append("")

lines.append(
    "## FINAL STATE"
)

lines.append("")

lines.append(
    "**PIPELINE:** EVIDENCE-TO-DECISION"
)

lines.append(
    "**STATE:** COMPLETE DEMONSTRATION STATE"
)

lines.append(
    "**VERIFICATION MODE:** DEMONSTRATION"
)

lines.append(
    "**EVIDENCE ACTUALITY:** ASSUMED_FOR_DEMO"
)

lines.append(
    "**REAL DOCUMENT VERIFICATION:** NOT_PERFORMED"
)

lines.append("")

lines.append(
    "## RESULTS"
)

lines.append("")

lines.append(
    f"- Cases: {len(final_records)}"
)

lines.append(
    f"- Required evidence: {output['total_required_evidence']}"
)

lines.append(
    f"- Verified in demonstration: {output['verified_demo']}"
)

lines.append(
    "- Rejected: 0"
)

lines.append(
    "- Not verified: 0"
)

lines.append(
    f"- Ready for formal approval review: {len(final_records)}"
)

lines.append("")

for item in final_records:

    lines.append(
        f"### {item['review_id']} — {item['case_id']}"
    )

    lines.append("")

    lines.append(
        f"- Severity: {item.get('severity')}"
    )

    lines.append(
        "- Human review: COMPLETED"
    )

    lines.append(
        "- Evidence status: VERIFIED_DEMO"
    )

    lines.append(
        "- Ready for formal approval review: YES"
    )

    lines.append("")

    for evidence in item["required_evidence"]:

        lines.append(
            f"- `{evidence['evidence_type']}` — VERIFIED_DEMO"
        )

    lines.append("")

lines.append(
    "## CRITICAL LIMITATION"
)

lines.append("")

lines.append(
    "This is a demonstration-only final state."
)

lines.append(
    "Evidence verification is assumed for demonstration purposes."
)

lines.append(
    "No real primary documents were independently verified by this gate."
)

lines.append(
    "This artifact must not be interpreted as formal operational approval."
)

lines.append("")

lines.append(
    "## AUTHORIZATION"
)

lines.append("")

lines.append(
    "FORMAL_APPROVAL: READY_FOR_HUMAN_REVIEW"
)

lines.append(
    "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
)

lines.append(
    "PRODUCTION_AUTHORIZATION: BLOCKED"
)

lines.append(
    "PRODUCTION_DB_WRITE: FALSE"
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

lines.append("")

lines.append(
    "## FINAL SAFETY"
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
print(" A18 KTJ DEMO FINAL GATE COMPLETE")
print("============================================================")

print(
    "STATE:",
    "COMPLETE_DEMONSTRATION_STATE"
)

print(
    "CASES:",
    len(final_records)
)

print(
    "REQUIRED_EVIDENCE:",
    output["total_required_evidence"]
)

print(
    "VERIFIED_DEMO:",
    output["verified_demo"]
)

print(
    "READY_FOR_FORMAL_APPROVAL_REVIEW:",
    len(final_records)
)

print(
    "REAL_DOCUMENT_VERIFICATION:",
    "NOT_PERFORMED"
)

print(
    "FINAL_REGISTER:",
    final_path
)

print(
    "REPORT:",
    report_path
)

print(
    "FORMAL_APPROVAL:",
    "READY_FOR_HUMAN_REVIEW"
)

print(
    "PRODUCTION_AUTHORIZATION:",
    "BLOCKED"
)

PY

echo
echo "=== 3. VERIFY FINAL ARTIFACTS ==="

ls -lh \
  "$FINAL_REGISTER" \
  "$FINAL_REPORT"

echo
echo "=== 4. FINAL SUMMARY ==="

python3 - "$FINAL_REGISTER" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])

data = json.loads(
    path.read_text(
        encoding="utf-8"
    )
)

print("VERSION:", data.get("final_gate_version"))
print("STATE:", data.get("state"))
print("VERIFICATION_MODE:", data.get("verification_mode"))
print("EVIDENCE_ACTUALITY:", data.get("evidence_actuality"))
print("REAL_DOCUMENT_VERIFICATION:", data.get("real_document_verification"))
print("TOTAL_CASES:", data.get("total_cases"))
print("TOTAL_REQUIRED_EVIDENCE:", data.get("total_required_evidence"))
print("VERIFIED_DEMO:", data.get("verified_demo"))
print("READY_FOR_FORMAL_APPROVAL_REVIEW:", data.get("ready_for_formal_approval_review"))
print("FORMAL_APPROVAL:", data.get("formal_approval"))
print("APPROVED_OPERATIONAL_DATASET_CREATED:", data.get("approved_operational_dataset_created"))
print("PRODUCTION_AUTHORIZATION:", data.get("production_authorization"))
print("PRODUCTION_DB_WRITE:", data.get("production_db_write"))
print("TELEGRAM_SEND:", data.get("telegram_send"))
print("AUTOMATED_OPERATIONAL_DECISION:", data.get("automated_operational_decision"))

PY

echo
echo "=== FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "APPROVED_OPERATIONAL_DATASET: NOT_CREATED"
echo "FORMAL_APPROVAL: READY_FOR_HUMAN_REVIEW"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ v1.9.7 FINAL DEMONSTRATION STATE"
echo " EVIDENCE-TO-DECISION PIPELINE: COMPLETE"
echo "============================================================"
