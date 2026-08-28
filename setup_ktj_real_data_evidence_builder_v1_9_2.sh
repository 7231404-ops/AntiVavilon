#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
REAL_REVIEW="$ROOT/09_REAL_HUMAN_REVIEW"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

RAW_DATA="ktz_data/daily_raw_data.csv"
DECISION_HISTORY="data/a18_ktj_decision_history.json"
EXECUTION_TRACKER="data/a18_ktj_execution_tracker.json"
ALERT_JOURNAL="data/a18_ktj_alert_journal.json"

DRAFT="$REAL_REVIEW/approved_operational_findings_draft.json"
REPORT="$REPORTS/REAL_DATA_EVIDENCE_BUILDER_REPORT.md"

echo "============================================================"
echo " A18 KTJ REAL DATA EVIDENCE BUILDER v1.9.2"
echo " FORENSIC EVIDENCE PACK"
echo " MODE: READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL_REVIEW"
mkdir -p "$REPORTS"

echo
echo "=== 1. VERIFY SOURCE FILES ==="

for FILE in \
    "$RAW_DATA" \
    "$DECISION_HISTORY" \
    "$EXECUTION_TRACKER"
do
    if [ ! -f "$FILE" ]; then
        echo "SOURCE_NOT_FOUND: $FILE"
        exit 1
    fi

    echo "SOURCE_FOUND: $FILE"
done

echo
echo "=== 2. BUILD FORENSIC EVIDENCE DRAFT ==="

python3 - "$DRAFT" "$REPORT" <<'PY'
import csv
import json
import sys
from pathlib import Path

draft_path = Path(sys.argv[1])
report_path = Path(sys.argv[2])

root = Path(".")

raw_path = root / "ktz_data/daily_raw_data.csv"
decision_path = root / "data/a18_ktj_decision_history.json"
tracker_path = root / "data/a18_ktj_execution_tracker.json"

# ------------------------------------------------------------
# READ REAL OPERATIONAL SOURCES
# ------------------------------------------------------------

with raw_path.open(
    "r",
    encoding="utf-8-sig",
    errors="replace",
    newline=""
) as f:

    reader = csv.DictReader(f)

    raw_records = list(reader)


decision_history = json.loads(
    decision_path.read_text(
        encoding="utf-8"
    )
)

execution_tracker = json.loads(
    tracker_path.read_text(
        encoding="utf-8"
    )
)

# ------------------------------------------------------------
# IMPORTANT:
# This file is a DRAFT.
#
# It is NOT yet an approved operational dataset.
#
# No production authorization is created.
# No Telegram notification is sent.
# ------------------------------------------------------------

records = []

for index, row in enumerate(
    raw_records,
    1
):

    actual = float(
        row["Расход_Факт_кг"]
    )

    norm = float(
        row["Расход_Норма_кг"]
    )

    deviation = actual - norm

    # Only create a finding when actual
    # consumption exceeds normative value.

    if deviation <= 0:
        continue

    if deviation >= 100:
        severity = "HIGH"

    elif deviation >= 50:
        severity = "MEDIUM"

    else:
        severity = "LOW"

    case_id = (
        f"KTJ-{row['Дата']}-"
        f"{row['Локомотив']}"
    )

    review_id = (
        f"REVIEW-{index:03d}"
    )

    evidence_reference = (
        f"EVIDENCE-KTZ-"
        f"{row['Дата']}-"
        f"{row['Локомотив']}"
    )

    finding_text = (
        f"Выявлено отклонение фактического "
        f"расхода топлива от нормативного: "
        f"факт={actual:.0f} кг, "
        f"норма={norm:.0f} кг, "
        f"отклонение=+{deviation:.0f} кг. "
        f"Локомотив: {row['Локомотив']}. "
        f"Машинист: {row['Машинист']}. "
        f"Участок: {row['Участок']}. "
        f"Пробег: {row['Пробег_км']} км."
    )

    records.append({

        "review_id":
            review_id,

        "case_id":
            case_id,

        "control_id":
            "C26",

        "severity":
            severity,

        "finding_text":
            finding_text,

        "evidence_reference":
            evidence_reference,

        "source_file":
            str(raw_path),

        "source_record":
            row,

        "derived_metrics": {
            "actual_consumption_kg":
                actual,

            "norm_consumption_kg":
                norm,

            "deviation_kg":
                deviation,

            "deviation_percent":
                round(
                    deviation
                    / norm
                    * 100,
                    2
                )
                if norm
                else None
        },

        "review_status":
            "PENDING_APPROVAL",

        "real_human_review":
            False
    })

draft = {

    "validator_version":
        "1.9.2",

    "dataset_status":
        "PENDING_APPROVAL",

    "data_origin":
        "OPERATIONAL_SOURCE_DRAFT",

    "source_id":
        "KTJ_PILOT_SOURCE_001_PENDING",

    "period":
        "2026-07-17/2026-07-17",

    "approved_by":
        None,

    "approval_reference":
        None,

    "approval_status":
        "NOT_APPROVED",

    "real_human_review_allowed":
        False,

    "production_authorization":
        False,

    "production_db_write":
        False,

    "telegram_send":
        False,

    "automated_operational_decision":
        False,

    "source_files": [

        str(raw_path),

        str(decision_path),

        str(tracker_path)

    ],

    "operational_context": {

        "decision_history_records":
            len(
                decision_history
            ),

        "execution_tracker_records":
            len(
                execution_tracker
            ),

        "open_execution_items":
            sum(
                1
                for item
                in execution_tracker
                if item.get(
                    "status"
                ) == "OPEN"
            )
    },

    "records":
        records
}

draft_path.write_text(
    json.dumps(
        draft,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

# ------------------------------------------------------------
# REPORT
# ------------------------------------------------------------

lines = []

lines.append(
    "# A18 KTJ REAL DATA EVIDENCE BUILDER v1.9.2"
)

lines.append("")

lines.append(
    "## STATUS"
)

lines.append("")

lines.append(
    "**DATASET STATUS:** PENDING_APPROVAL"
)

lines.append(
    "**DATA ORIGIN:** OPERATIONAL_SOURCE_DRAFT"
)

lines.append(
    "**REAL HUMAN REVIEW:** NOT_STARTED"
)

lines.append(
    "**REAL HUMAN REVIEW ALLOWED:** FALSE"
)

lines.append(
    "**PRODUCTION AUTHORIZATION:** BLOCKED"
)

lines.append("")

lines.append(
    "## SOURCE FILES"
)

lines.append("")

lines.append(
    f"- {raw_path}"
)

lines.append(
    f"- {decision_path}"
)

lines.append(
    f"- {tracker_path}"
)

lines.append("")

lines.append(
    "## FINDINGS"
)

lines.append("")

lines.append(
    f"- Raw operational records: {len(raw_records)}"
)

lines.append(
    f"- Generated findings: {len(records)}"
)

lines.append(
    f"- Decision history records: "
    f"{len(decision_history)}"
)

lines.append(
    f"- Execution tracker records: "
    f"{len(execution_tracker)}"
)

lines.append(
    f"- Open execution items: "
    f"{sum(1 for x in execution_tracker if x.get('status') == 'OPEN')}"
)

lines.append("")

lines.append(
    "## IMPORTANT"
)

lines.append("")

lines.append(
    "This artifact is a forensic draft generated "
    "from existing operational source files."
)

lines.append(
    "It is not an approved operational dataset."
)

lines.append(
    "No human reviewer has yet confirmed the findings."
)

lines.append(
    "No production activation is authorized."
)

lines.append("")

lines.append(
    "## REQUIRED APPROVAL"
)

lines.append("")

lines.append(
    "Before real human review:"
)

lines.append(
    "1. Confirm the operational source."
)

lines.append(
    "2. Confirm the authorized approver."
)

lines.append(
    "3. Assign approval reference."
)

lines.append(
    "4. Rename/copy the approved dataset to:"
)

lines.append(
    "09_REAL_HUMAN_REVIEW/approved_operational_findings.json"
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
    "REAL_HUMAN_REVIEW: NOT_STARTED"
)

lines.append(
    "PRODUCTION_AUTHORIZATION: BLOCKED"
)

report_path.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print(
    "DRAFT_CREATED:",
    draft_path
)

print(
    "RAW_RECORDS:",
    len(raw_records)
)

print(
    "FINDINGS_CREATED:",
    len(records)
)

print(
    "STATUS:",
    "PENDING_APPROVAL"
)

print(
    "REAL_HUMAN_REVIEW_ALLOWED:",
    False
)

print(
    "REPORT:",
    report_path
)

PY

echo
echo "=== 3. VERIFY DRAFT ==="

ls -lh \
  "$DRAFT" \
  "$REPORT"

echo
echo "=== 4. EXTRACT STATUS ==="

grep -E \
  "DATASET STATUS|DATA ORIGIN|REAL HUMAN REVIEW|PRODUCTION AUTHORIZATION|Raw operational records|Generated findings|Open execution items" \
  "$REPORT" \
  || true

echo
echo "=== 5. FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "REAL_HUMAN_REVIEW: NOT_STARTED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

echo
echo "============================================================"
echo " A18 KTJ REAL DATA EVIDENCE BUILDER v1.9.2 COMPLETE"
echo " STATUS: PENDING_APPROVAL"
echo "============================================================"

