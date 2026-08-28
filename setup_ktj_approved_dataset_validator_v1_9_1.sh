#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
DATASET="$REAL_REVIEW/approved_operational_findings.json"
VALIDATION="$REAL_REVIEW/approved_dataset_validation.json"
REPORT="$ROOT/05_A18_IMPLEMENTATION/reports/APPROVED_OPERATIONAL_DATA_VALIDATION_REPORT.md"

echo "============================================================"
echo " A18 KTJ APPROVED DATASET VALIDATOR v1.9.1"
echo " STRICT OPERATIONAL DATA VALIDATION"
echo " MODE: READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$(dirname "$REPORT")"

echo
echo "=== 1. VERIFY DATASET EXISTENCE ==="

if [ ! -f "$DATASET" ]; then
    echo "APPROVED_DATASET: NOT_FOUND"
    echo
    echo "Create:"
    echo "$DATASET"
    echo
    echo "VALIDATION_STATUS: BLOCKED"
    exit 1
fi

echo "APPROVED_DATASET: FOUND"

echo
echo "=== 2. RUN STRICT VALIDATION ==="

python3 - "$DATASET" "$VALIDATION" "$REPORT" <<'PY'
import json
import re
import sys
from pathlib import Path
from datetime import date

dataset_path = Path(sys.argv[1])
validation_path = Path(sys.argv[2])
report_path = Path(sys.argv[3])

errors = []
warnings = []

try:
    data = json.loads(
        dataset_path.read_text(
            encoding="utf-8"
        )
    )
except Exception as exc:
    errors.append(
        f"INVALID_JSON: {exc}"
    )
    data = {}

required_top = [
    "data_origin",
    "source_id",
    "period",
    "approved_by",
    "approval_reference",
    "records",
]

for field in required_top:
    if field not in data:
        errors.append(
            f"MISSING_TOP_LEVEL_FIELD: {field}"
        )

if data.get("data_origin") != "APPROVED_OPERATIONAL":
    errors.append(
        "DATA_ORIGIN_MUST_BE_APPROVED_OPERATIONAL"
    )

if data.get("data_origin") in {
    "SYNTHETIC",
    "SYNTHETIC_BASELINE",
    "SYNTHETIC_REVIEW_SIMULATION",
}:
    errors.append(
        "SYNTHETIC_DATA_CANNOT_ENTER_REAL_HUMAN_REVIEW"
    )

for field in [
    "source_id",
    "approved_by",
    "approval_reference",
]:
    value = data.get(field)

    if not isinstance(value, str) or not value.strip():
        errors.append(
            f"EMPTY_REQUIRED_FIELD: {field}"
        )

period = data.get(
    "period",
    ""
)

period_match = re.fullmatch(
    r"(\d{4}-\d{2}-\d{2})/(\d{4}-\d{2}-\d{2})",
    str(period),
)

if not period_match:
    errors.append(
        "INVALID_PERIOD_FORMAT: expected YYYY-MM-DD/YYYY-MM-DD"
    )
else:
    try:
        start = date.fromisoformat(
            period_match.group(1)
        )

        end = date.fromisoformat(
            period_match.group(2)
        )

        if start > end:
            errors.append(
                "INVALID_PERIOD: START_AFTER_END"
            )

    except ValueError:
        errors.append(
            "INVALID_PERIOD_DATE"
        )

records = data.get(
    "records",
    []
)

if not isinstance(records, list):
    errors.append(
        "RECORDS_MUST_BE_ARRAY"
    )
    records = []

if len(records) == 0:
    errors.append(
        "NO_OPERATIONAL_RECORDS"
    )

required_record = [
    "review_id",
    "case_id",
    "control_id",
    "severity",
    "finding_text",
    "evidence_reference",
]

allowed_controls = {
    "C02",
    "C05",
    "C06",
    "C08",
    "C09",
    "C10",
    "C11",
    "C12",
    "C13",
    "C26",
}

allowed_severity = {
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL",
}

review_ids = set()
case_ids = set()
evidence_ids = set()

for index, record in enumerate(records, 1):

    if not isinstance(record, dict):
        errors.append(
            f"RECORD_{index}_MUST_BE_OBJECT"
        )
        continue

    for field in required_record:

        if field not in record:
            errors.append(
                f"RECORD_{index}_MISSING_FIELD: {field}"
            )

    review_id = record.get(
        "review_id"
    )

    case_id = record.get(
        "case_id"
    )

    control_id = record.get(
        "control_id"
    )

    severity = record.get(
        "severity"
    )

    finding_text = record.get(
        "finding_text"
    )

    evidence_reference = record.get(
        "evidence_reference"
    )

    if not review_id:
        errors.append(
            f"RECORD_{index}_EMPTY_REVIEW_ID"
        )
    elif review_id in review_ids:
        errors.append(
            f"DUPLICATE_REVIEW_ID: {review_id}"
        )
    else:
        review_ids.add(
            review_id
        )

    if not case_id:
        errors.append(
            f"RECORD_{index}_EMPTY_CASE_ID"
        )
    else:
        case_ids.add(
            case_id
        )

    if control_id not in allowed_controls:
        errors.append(
            f"RECORD_{index}_INVALID_CONTROL_ID: {control_id}"
        )

    if severity not in allowed_severity:
        errors.append(
            f"RECORD_{index}_INVALID_SEVERITY: {severity}"
        )

    if not isinstance(
        finding_text,
        str
    ) or not finding_text.strip():
        errors.append(
            f"RECORD_{index}_EMPTY_FINDING_TEXT"
        )

    if not evidence_reference:
        errors.append(
            f"RECORD_{index}_EMPTY_EVIDENCE_REFERENCE"
        )
    else:
        evidence_ids.add(
            evidence_reference
        )

if len(records) > 0 and len(evidence_ids) < len(records):
    warnings.append(
        "MULTIPLE_RECORDS_SHARE_EVIDENCE_REFERENCE"
    )

validation_status = (
    "PASS"
    if not errors
    else "BLOCKED"
)

output = {
    "validator_version": "1.9.1",
    "dataset": str(dataset_path),
    "data_origin": data.get(
        "data_origin"
    ),
    "source_id": data.get(
        "source_id"
    ),
    "period": data.get(
        "period"
    ),
    "approved_by": data.get(
        "approved_by"
    ),
    "approval_reference": data.get(
        "approval_reference"
    ),
    "record_count": len(records),
    "unique_review_ids": len(review_ids),
    "unique_case_ids": len(case_ids),
    "unique_evidence_references": len(evidence_ids),
    "errors": errors,
    "warnings": warnings,
    "validation_status": validation_status,
    "real_human_review_allowed": (
        validation_status == "PASS"
    ),
    "production_authorization": False,
    "production_db_write": False,
    "telegram_send": False,
    "automated_operational_decision": False,
}

validation_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

lines = []

lines.append(
    "# A18 KTJ APPROVED OPERATIONAL DATA VALIDATION"
)

lines.append("")

lines.append(
    "## VALIDATION STATUS"
)

lines.append("")

lines.append(
    f"**STATUS:** {validation_status}"
)

lines.append(
    f"**REAL HUMAN REVIEW ALLOWED:** "
    f"{output['real_human_review_allowed']}"
)

lines.append(
    "**PRODUCTION AUTHORIZATION:** BLOCKED"
)

lines.append(
    "**MODE:** READ_ONLY / NO SEND"
)

lines.append("")

lines.append(
    "## DATASET"
)

lines.append("")

lines.append(
    f"- Data origin: {output['data_origin']}"
)

lines.append(
    f"- Source ID: {output['source_id']}"
)

lines.append(
    f"- Period: {output['period']}"
)

lines.append(
    f"- Approved by: {output['approved_by']}"
)

lines.append(
    f"- Approval reference: "
    f"{output['approval_reference']}"
)

lines.append(
    f"- Records: {output['record_count']}"
)

lines.append("")

lines.append(
    "## ERRORS"
)

lines.append("")

if errors:
    for error in errors:
        lines.append(
            f"- BLOCKED: {error}"
        )
else:
    lines.append(
        "- None"
    )

lines.append("")

lines.append(
    "## WARNINGS"
)

lines.append("")

if warnings:
    for warning in warnings:
        lines.append(
            f"- WARNING: {warning}"
        )
else:
    lines.append(
        "- None"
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

if validation_status == "PASS":
    lines.append(
        "Approved operational dataset passed validation."
    )
    lines.append(
        "Real human review gate may proceed."
    )
    lines.append(
        "Production activation remains separately blocked."
    )
else:
    lines.append(
        "Approved operational dataset did not pass validation."
    )
    lines.append(
        "Real human review gate remains BLOCKED."
    )
    lines.append(
        "Correct the dataset and rerun validation."
    )

report_path.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print(
    "VALIDATION_STATUS:",
    validation_status
)

print(
    "RECORDS:",
    len(records)
)

print(
    "ERRORS:",
    len(errors)
)

print(
    "WARNINGS:",
    len(warnings)
)

print(
    "REAL_HUMAN_REVIEW_ALLOWED:",
    output[
        "real_human_review_allowed"
    ]
)

print(
    "VALIDATION:",
    validation_path
)

print(
    "REPORT:",
    report_path
)

if errors:
    sys.exit(1)

PY

echo
echo "=== 3. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ APPROVED DATASET VALIDATOR v1.9.1 COMPLETE"
echo "============================================================"

