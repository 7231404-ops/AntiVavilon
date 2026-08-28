#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

REGISTER="$REAL_REVIEW/evidence_verification_register.json"
VERIFICATION="$REAL_REVIEW/evidence_verification_intake.json"
REPORT="$REPORTS/EVIDENCE_VERIFICATION_INTAKE_REPORT.md"

echo "============================================================"
echo " A18 KTJ EVIDENCE VERIFICATION INTAKE GATE v1.9.6"
echo " REAL OPERATIONAL FINDINGS"
echo " MODE: NON-INTERACTIVE / READ_ONLY / SHADOW / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY VERIFICATION REGISTER ==="

if [ ! -f "$REGISTER" ]; then
    echo "VERIFICATION_REGISTER_NOT_FOUND: $REGISTER"
    exit 1
fi

echo "VERIFICATION_REGISTER_FOUND: $REGISTER"

echo
echo "=== 2. VERIFY INTAKE ARGUMENTS ==="

REVIEWER_ID=""
REVIEWER_ROLE=""

declare -A DOC_REF
declare -A DOC_SOURCE
declare -A DOC_DATE
declare -A DOC_STATUS
declare -A DOC_COMMENT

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

        --review-001-waybill-ref)
            DOC_REF["REVIEW-001|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-001-waybill-source)
            DOC_SOURCE["REVIEW-001|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-001-waybill-date)
            DOC_DATE["REVIEW-001|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-001-waybill-status)
            DOC_STATUS["REVIEW-001|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-001-waybill-comment)
            DOC_COMMENT["REVIEW-001|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-001-fuel-ref)
            DOC_REF["REVIEW-001|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-001-fuel-source)
            DOC_SOURCE["REVIEW-001|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-001-fuel-date)
            DOC_DATE["REVIEW-001|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-001-fuel-status)
            DOC_STATUS["REVIEW-001|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-001-fuel-comment)
            DOC_COMMENT["REVIEW-001|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-001-conditions-ref)
            DOC_REF["REVIEW-001|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-001-conditions-source)
            DOC_SOURCE["REVIEW-001|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-001-conditions-date)
            DOC_DATE["REVIEW-001|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-001-conditions-status)
            DOC_STATUS["REVIEW-001|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-001-conditions-comment)
            DOC_COMMENT["REVIEW-001|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-003-waybill-ref)
            DOC_REF["REVIEW-003|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-003-waybill-source)
            DOC_SOURCE["REVIEW-003|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-003-waybill-date)
            DOC_DATE["REVIEW-003|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-003-waybill-status)
            DOC_STATUS["REVIEW-003|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-003-waybill-comment)
            DOC_COMMENT["REVIEW-003|WAYBILL"]="${2:-}"
            shift 2
            ;;

        --review-003-fuel-ref)
            DOC_REF["REVIEW-003|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-003-fuel-source)
            DOC_SOURCE["REVIEW-003|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-003-fuel-date)
            DOC_DATE["REVIEW-003|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-003-fuel-status)
            DOC_STATUS["REVIEW-003|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-003-fuel-comment)
            DOC_COMMENT["REVIEW-003|PRIMARY_FUEL_RECORD"]="${2:-}"
            shift 2
            ;;

        --review-003-conditions-ref)
            DOC_REF["REVIEW-003|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-003-conditions-source)
            DOC_SOURCE["REVIEW-003|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-003-conditions-date)
            DOC_DATE["REVIEW-003|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-003-conditions-status)
            DOC_STATUS["REVIEW-003|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        --review-003-conditions-comment)
            DOC_COMMENT["REVIEW-003|OPERATIONAL_CONDITIONS"]="${2:-}"
            shift 2
            ;;

        *)
            echo "UNKNOWN_ARGUMENT: $1"
            exit 1
            ;;
    esac
done

if [ -z "$REVIEWER_ID" ] || [ -z "$REVIEWER_ROLE" ]; then
    echo
    echo "ERROR: REVIEWER_ID_AND_ROLE_REQUIRED"
    echo "NO_DATA_MODIFIED: TRUE"
    exit 1
fi

echo "REVIEWER_ID: $REVIEWER_ID"
echo "REVIEWER_ROLE: $REVIEWER_ROLE"

echo
echo "=== 3. PROCESS VERIFICATION INTAKE ==="

python3 - "$REGISTER" "$VERIFICATION" "$REPORT" \
"$REVIEWER_ID" "$REVIEWER_ROLE" \
"${DOC_REF[REVIEW-001|WAYBILL]:-}" \
"${DOC_SOURCE[REVIEW-001|WAYBILL]:-}" \
"${DOC_DATE[REVIEW-001|WAYBILL]:-}" \
"${DOC_STATUS[REVIEW-001|WAYBILL]:-}" \
"${DOC_COMMENT[REVIEW-001|WAYBILL]:-}" \
"${DOC_REF[REVIEW-001|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_SOURCE[REVIEW-001|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_DATE[REVIEW-001|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_STATUS[REVIEW-001|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_COMMENT[REVIEW-001|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_REF[REVIEW-001|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_SOURCE[REVIEW-001|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_DATE[REVIEW-001|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_STATUS[REVIEW-001|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_COMMENT[REVIEW-001|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_REF[REVIEW-003|WAYBILL]:-}" \
"${DOC_SOURCE[REVIEW-003|WAYBILL]:-}" \
"${DOC_DATE[REVIEW-003|WAYBILL]:-}" \
"${DOC_STATUS[REVIEW-003|WAYBILL]:-}" \
"${DOC_COMMENT[REVIEW-003|WAYBILL]:-}" \
"${DOC_REF[REVIEW-003|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_SOURCE[REVIEW-003|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_DATE[REVIEW-003|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_STATUS[REVIEW-003|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_COMMENT[REVIEW-003|PRIMARY_FUEL_RECORD]:-}" \
"${DOC_REF[REVIEW-003|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_SOURCE[REVIEW-003|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_DATE[REVIEW-003|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_STATUS[REVIEW-003|OPERATIONAL_CONDITIONS]:-}" \
"${DOC_COMMENT[REVIEW-003|OPERATIONAL_CONDITIONS]:-}" \
<<'PY'
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

register_path = Path(sys.argv[1])
verification_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

reviewer_id = sys.argv[4]
reviewer_role = sys.argv[5]

args = sys.argv[6:]

fields = [
    "ref",
    "source",
    "date",
    "status",
    "comment"
]

keys = [
    "REVIEW-001|WAYBILL",
    "REVIEW-001|PRIMARY_FUEL_RECORD",
    "REVIEW-001|OPERATIONAL_CONDITIONS",
    "REVIEW-003|WAYBILL",
    "REVIEW-003|PRIMARY_FUEL_RECORD",
    "REVIEW-003|OPERATIONAL_CONDITIONS",
]

documents = {}

for index, key in enumerate(keys):
    start = index * 5
    documents[key] = {
        fields[i]: args[start + i]
        for i in range(5)
    }

register = json.loads(
    register_path.read_text(
        encoding="utf-8"
    )
)

records = register.get(
    "verification_records",
    []
)

if not records:
    print("ERROR: NO_VERIFICATION_RECORDS")
    sys.exit(1)

allowed_statuses = {
    "VERIFIED",
    "REJECTED",
    "NOT_VERIFIED"
}

verification_records = []

verified_total = 0
rejected_total = 0
not_verified_total = 0

for record in records:

    review_id = record.get(
        "review_id"
    )

    case_id = record.get(
        "case_id"
    )

    required_evidence = []

    for evidence in record.get(
        "required_evidence",
        []
    ):

        evidence_type = evidence.get(
            "evidence_type"
        )

        key = f"{review_id}|{evidence_type}"

        document = documents.get(
            key,
            {}
        )

        status = (
            document.get("status", "")
            .strip()
            .upper()
        )

        if status not in allowed_statuses:
            status = "NOT_VERIFIED"

        reference = document.get(
            "ref",
            ""
        ).strip()

        source = document.get(
            "source",
            ""
        ).strip()

        date = document.get(
            "date",
            ""
        ).strip()

        comment = document.get(
            "comment",
            ""
        ).strip()

        if status == "VERIFIED":

            if not reference or not source or not date or not comment:
                print(
                    "WARNING:",
                    key,
                    "VERIFIED requires reference, source, date and comment."
                )
                status = "NOT_VERIFIED"

        if status == "VERIFIED":
            verified_total += 1
        elif status == "REJECTED":
            rejected_total += 1
        else:
            not_verified_total += 1

        required_evidence.append({

            "evidence_type":
                evidence_type,

            "description":
                evidence.get(
                    "description"
                ),

            "document_reference":
                reference or None,

            "document_source":
                source or None,

            "document_date":
                date or None,

            "verification_status":
                status,

            "verified_by":
                reviewer_id if status == "VERIFIED" else None,

            "verified_at":
                datetime.now(
                    timezone.utc
                ).isoformat()
                if status == "VERIFIED"
                else None,

            "verification_comment":
                comment or None
        })

    all_verified = all(
        item["verification_status"] == "VERIFIED"
        for item in required_evidence
    )

    if all_verified:
        verification_status = "READY_FOR_FORMAL_APPROVAL_REVIEW"
    elif any(
        item["verification_status"] == "REJECTED"
        for item in required_evidence
    ):
        verification_status = "EVIDENCE_REJECTED"
    else:
        verification_status = "EVIDENCE_PENDING"

    verification_records.append({

        "review_id":
            review_id,

        "case_id":
            case_id,

        "control_id":
            record.get(
                "control_id"
            ),

        "severity":
            record.get(
                "severity"
            ),

        "reviewer_decision":
            record.get(
                "reviewer_decision"
            ),

        "verification_status":
            verification_status,

        "required_evidence":
            required_evidence,

        "all_required_evidence_verified":
            all_verified,

        "formal_approval_allowed":
            False,

        "production_authorization":
            False
    })

output = {

    "evidence_verification_intake_version":
        "1.9.6",

    "gate_name":
        "A18_KTJ_EVIDENCE_VERIFICATION_INTAKE",

    "mode":
        "NON_INTERACTIVE_READ_ONLY_SHADOW_NO_SEND",

    "source_register":
        str(register_path),

    "reviewer_id":
        reviewer_id,

    "reviewer_role":
        reviewer_role,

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
            verified_total
            + rejected_total
            + not_verified_total,

        "verified":
            verified_total,

        "rejected":
            rejected_total,

        "not_verified":
            not_verified_total,

        "cases_ready_for_formal_approval_review":
            sum(
                1
                for item in verification_records
                if item["all_required_evidence_verified"]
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

lines = [
    "# A18 KTJ EVIDENCE VERIFICATION INTAKE GATE v1.9.6",
    "",
    "## GATE STATUS",
    "",
    "**MODE:** NON-INTERACTIVE / READ_ONLY / SHADOW / NO SEND",
    "**FORMAL APPROVAL:** BLOCKED",
    "**APPROVED OPERATIONAL DATASET:** NOT_CREATED",
    "**PRODUCTION AUTHORIZATION:** BLOCKED",
    "",
    "## REVIEWER",
    "",
    f"- Reviewer ID: `{reviewer_id}`",
    f"- Reviewer role: `{reviewer_role}`",
    "",
    "## VERIFICATION SUMMARY",
    "",
    f"- Cases: {len(verification_records)}",
    f"- Required evidence: {verified_total + rejected_total + not_verified_total}",
    f"- Verified: {verified_total}",
    f"- Rejected: {rejected_total}",
    f"- Not verified: {not_verified_total}",
    f"- Ready for formal approval review: {output['verification_summary']['cases_ready_for_formal_approval_review']}",
    ""
]

for item in verification_records:

    lines.append(
        f"## {item['review_id']} — {item['case_id']}"
    )

    lines.append("")

    lines.append(
        f"- Verification status: **{item['verification_status']}**"
    )

    lines.append(
        f"- All required evidence verified: `{item['all_required_evidence_verified']}`"
    )

    lines.append("")

    for evidence in item["required_evidence"]:

        lines.append(
            f"### {evidence['evidence_type']}"
        )

        lines.append("")

        lines.append(
            f"- Document reference: {evidence['document_reference'] or 'NOT_REGISTERED'}"
        )

        lines.append(
            f"- Document source: {evidence['document_source'] or 'NOT_REGISTERED'}"
        )

        lines.append(
            f"- Document date: {evidence['document_date'] or 'NOT_REGISTERED'}"
        )

        lines.append(
            f"- Verification status: **{evidence['verification_status']}**"
        )

        lines.append(
            f"- Verified by: {evidence['verified_by'] or 'NOT_REGISTERED'}"
        )

        lines.append(
            f"- Verification comment: {evidence['verification_comment'] or 'NOT_REGISTERED'}"
        )

        lines.append("")

lines.extend([
    "## CONTROL RULE",
    "",
    "Only evidence explicitly marked VERIFIED with complete document metadata may satisfy an evidence requirement.",
    "REJECTED and NOT_VERIFIED evidence do not satisfy the requirement.",
    "All required evidence must be VERIFIED before a case may enter formal approval review.",
    "Formal approval is NOT granted automatically.",
    "",
    "## SAFETY",
    "",
    "PRODUCTION_SEND: BLOCKED",
    "TELEGRAM_SEND: NOT_EXECUTED",
    "PRODUCTION_JOURNAL: NOT_MODIFIED",
    "AUTOMATED_OPERATIONAL_DECISION: DISABLED",
    "APPROVED_OPERATIONAL_DATASET: NOT_CREATED",
    "FORMAL_APPROVAL: BLOCKED",
    "PRODUCTION_AUTHORIZATION: BLOCKED"
])

report_path.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print()
print("============================================================")
print(" EVIDENCE VERIFICATION INTAKE COMPLETE")
print("============================================================")

print("CASES:", len(verification_records))
print(
    "REQUIRED_EVIDENCE:",
    verified_total + rejected_total + not_verified_total
)
print("VERIFIED:", verified_total)
print("REJECTED:", rejected_total)
print("NOT_VERIFIED:", not_verified_total)
print(
    "READY_FOR_FORMAL_APPROVAL_REVIEW:",
    output["verification_summary"][
        "cases_ready_for_formal_approval_review"
    ]
)

print(
    "VERIFICATION_INTAKE:",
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
echo "=== 4. VERIFY ARTIFACTS ==="

ls -lh \
  "$VERIFICATION" \
  "$REPORT"

echo
echo "=== 5. INTAKE SUMMARY ==="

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

summary = data.get(
    "verification_summary",
    {}
)

print(
    "VERSION:",
    data.get(
        "evidence_verification_intake_version"
    )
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

print(
    "READY_FOR_FORMAL_APPROVAL_REVIEW:",
    summary.get(
        "cases_ready_for_formal_approval_review"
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
        "STATUS:",
        item.get(
            "verification_status"
        )
    )

    print(
        "ALL_REQUIRED_EVIDENCE_VERIFIED:",
        item.get(
            "all_required_evidence_verified"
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
echo " A18 KTJ EVIDENCE VERIFICATION INTAKE v1.9.6 COMPLETE"
echo " STATUS: EVIDENCE_PENDING"
echo "============================================================"
