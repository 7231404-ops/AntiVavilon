#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

PREP="$REAL_REVIEW/human_review_preparation.json"
EVIDENCE_REGISTER="$REAL_REVIEW/evidence_completion_register.json"
REPORT="$REPORTS/EVIDENCE_COMPLETION_GATE_REPORT.md"

echo "============================================================"
echo " A18 KTJ EVIDENCE COMPLETION GATE v1.9.4"
echo " REAL OPERATIONAL FINDINGS"
echo " MODE: READ_ONLY / SHADOW / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY HUMAN REVIEW ARTIFACT ==="

if [ ! -f "$PREP" ]; then
    echo "PREPARATION_NOT_FOUND: $PREP"
    exit 1
fi

echo "PREPARATION_FOUND: $PREP"

echo
echo "=== 2. BUILD EVIDENCE COMPLETION REGISTER ==="

python3 - "$PREP" "$EVIDENCE_REGISTER" "$REPORT" <<'PY'
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

prep_path = Path(sys.argv[1])
register_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

prep = json.loads(
    prep_path.read_text(
        encoding="utf-8"
    )
)

review_results = prep.get(
    "review_results",
    []
)

if not review_results:
    print("ERROR: NO_REVIEW_RESULTS")
    sys.exit(1)

print()
print("============================================================")
print(" A18 KTJ EVIDENCE COMPLETION REVIEW")
print("============================================================")

print(
    "REVIEWER:",
    prep.get("reviewer_id")
)

print(
    "ROLE:",
    prep.get("reviewer_role")
)

print(
    "REVIEWED_RECORDS:",
    len(review_results)
)

completion_items = []

required_evidence = [
    {
        "evidence_type": "WAYBILL",
        "description": "Путевой лист / маршрутный документ за соответствующий рейс",
        "verification_required": True
    },
    {
        "evidence_type": "PRIMARY_FUEL_RECORD",
        "description": "Первичные данные фактического расхода топлива",
        "verification_required": True
    },
    {
        "evidence_type": "OPERATIONAL_CONDITIONS",
        "description": "Подтверждение эксплуатационных условий выполнения рейса",
        "verification_required": True
    }
]

for item in review_results:

    review_id = item.get(
        "review_id"
    )

    case_id = item.get(
        "case_id"
    )

    decision = item.get(
        "reviewer_decision"
    )

    print()
    print("------------------------------------------------------------")
    print("REVIEW ID:", review_id)
    print("CASE ID:", case_id)
    print("DECISION:", decision)
    print("------------------------------------------------------------")

    if decision == "NEED_MORE_EVIDENCE":

        print(
            "STATUS: EVIDENCE_REQUIRED"
        )

        evidence_items = []

        for evidence in required_evidence:

            evidence_item = {
                "evidence_type":
                    evidence["evidence_type"],

                "description":
                    evidence["description"],

                "required":
                    True,

                "verification_required":
                    evidence["verification_required"],

                "verification_status":
                    "NOT_VERIFIED",

                "verified_by":
                    None,

                "verified_at":
                    None,

                "verification_comment":
                    None
            }

            evidence_items.append(
                evidence_item
            )

        completion_items.append({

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
                decision,

            "evidence_reference":
                item.get(
                    "evidence_reference"
                ),

            "reviewer_comment":
                item.get(
                    "reviewer_comment"
                ),

            "evidence_assessment":
                item.get(
                    "evidence_assessment"
                ),

            "completion_status":
                "EVIDENCE_REQUIRED",

            "required_evidence":
                evidence_items,

            "formal_approval_allowed":
                False,

            "production_authorization":
                False
        })

    else:

        print(
            "STATUS: NO_ADDITIONAL_EVIDENCE_REQUESTED"
        )

output = {

    "evidence_completion_version":
        "1.9.4",

    "gate_name":
        "A18_KTJ_EVIDENCE_COMPLETION_GATE",

    "mode":
        "READ_ONLY_SHADOW_NO_SEND",

    "source_dataset":
        str(prep_path),

    "reviewer_id":
        prep.get(
            "reviewer_id"
        ),

    "reviewer_role":
        prep.get(
            "reviewer_role"
        ),

    "reviewed_records":
        len(review_results),

    "evidence_required_records":
        len(completion_items),

    "completion_items":
        completion_items,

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
        False,

    "created_at":
        datetime.now(
            timezone.utc
        ).isoformat()
}

register_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

lines = []

lines.append(
    "# A18 KTJ EVIDENCE COMPLETION GATE v1.9.4"
)

lines.append("")

lines.append(
    "## GATE STATUS"
)

lines.append("")

lines.append(
    "**MODE:** READ_ONLY / SHADOW / NO SEND"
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
    "## REVIEWER"
)

lines.append("")

lines.append(
    f"- Reviewer ID: {prep.get('reviewer_id')}"
)

lines.append(
    f"- Reviewer role: {prep.get('reviewer_role')}"
)

lines.append("")

lines.append(
    "## EVIDENCE COMPLETION"
)

lines.append("")

lines.append(
    f"- Human reviewed records: {len(review_results)}"
)

lines.append(
    f"- Records requiring additional evidence: {len(completion_items)}"
)

lines.append("")

for item in completion_items:

    lines.append(
        f"### {item['review_id']} — {item['case_id']}"
    )

    lines.append("")

    lines.append(
        f"- Severity: {item.get('severity')}"
    )

    lines.append(
        f"- Reviewer decision: {item.get('reviewer_decision')}"
    )

    lines.append(
        "- Completion status: EVIDENCE_REQUIRED"
    )

    lines.append("")

    lines.append(
        "**Required evidence:**"
    )

    lines.append("")

    for evidence in item["required_evidence"]:

        lines.append(
            f"- `{evidence['evidence_type']}` — "
            f"{evidence['description']} — "
            f"STATUS: NOT_VERIFIED"
        )

    lines.append("")

lines.append(
    "## CONTROL RULE"
)

lines.append("")

lines.append(
    "Evidence completion does not constitute operational approval."
)

lines.append(
    "Evidence must be independently verified by an authorized reviewer."
)

lines.append(
    "No approval metadata may be fabricated."
)

lines.append(
    "Formal approval remains BLOCKED until evidence requirements are resolved."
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
print(" EVIDENCE COMPLETION GATE COMPLETE")
print("============================================================")

print(
    "REVIEWED_RECORDS:",
    len(review_results)
)

print(
    "EVIDENCE_REQUIRED_RECORDS:",
    len(completion_items)
)

for item in completion_items:

    print(
        item["review_id"],
        "|",
        item["case_id"],
        "|",
        item["completion_status"]
    )

print(
    "EVIDENCE_REGISTER:",
    register_path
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
  "$EVIDENCE_REGISTER" \
  "$REPORT"

echo
echo "=== 4. REGISTER SUMMARY ==="

python3 - "$EVIDENCE_REGISTER" <<'PY'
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
    data.get("evidence_completion_version")
)

print(
    "REVIEWED_RECORDS:",
    data.get("reviewed_records")
)

print(
    "EVIDENCE_REQUIRED_RECORDS:",
    data.get("evidence_required_records")
)

for item in data.get(
    "completion_items",
    []
):

    print()
    print(
        "REVIEW_ID:",
        item.get("review_id")
    )

    print(
        "CASE_ID:",
        item.get("case_id")
    )

    print(
        "STATUS:",
        item.get("completion_status")
    )

    for evidence in item.get(
        "required_evidence",
        []
    ):

        print(
            "EVIDENCE:",
            evidence.get("evidence_type"),
            "|",
            evidence.get("verification_status")
        )

print()
print(
    "FORMAL_APPROVAL:",
    data.get("formal_approval_status")
)

print(
    "PRODUCTION_AUTHORIZATION:",
    data.get("production_authorization")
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
echo " A18 KTJ EVIDENCE COMPLETION GATE v1.9.4 COMPLETE"
echo " STATUS: EVIDENCE_REQUIRED"
echo "============================================================"
