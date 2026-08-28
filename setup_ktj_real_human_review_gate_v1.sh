#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION"
CONTROL="$BASE/CONTROL_ENGINE"
REPORTS="$BASE/reports"
SHADOW="$ROOT/08_OPERATIONAL_SHADOW"
REAL="$ROOT/09_REAL_HUMAN_REVIEW"

SOURCE="$REAL/approved_operational_findings.json"
REGISTER="$REAL/real_human_review_register.json"
ANALYTICS="$REAL/real_human_review_analytics.json"
REPORT="$REPORTS/REAL_HUMAN_REVIEW_GATE_REPORT.md"

REVIEWER="${A18_REVIEWER_ID:-}"

echo "============================================================"
echo " A18 KTJ REAL HUMAN REVIEW GATE v1.9"
echo " APPROVED OPERATIONAL DATA"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$REAL"
mkdir -p "$REPORTS"

echo
echo "=== 1. REVIEWER ID ==="

if [ -z "$REVIEWER" ]; then
    read -r -p "Enter reviewer ID: " REVIEWER
fi

if [ -z "$REVIEWER" ]; then
    echo "ERROR: REVIEWER ID REQUIRED"
    exit 1
fi

echo "REVIEWER_ID: $REVIEWER"

echo
echo "=== 2. VERIFY APPROVED OPERATIONAL DATA ==="

if [ ! -f "$SOURCE" ]; then
    echo
    echo "APPROVED DATASET NOT FOUND."
    echo
    echo "Create the dataset at:"
    echo "$SOURCE"
    echo
    echo "Required format:"
    echo
    cat <<'JSON'
{
  "data_origin": "APPROVED_OPERATIONAL",
  "source_id": "KTJ_PILOT_SOURCE_001",
  "period": "YYYY-MM-DD/YYYY-MM-DD",
  "approved_by": "AUTHORIZED_PERSON",
  "approval_reference": "APPROVAL-ID",
  "records": [
    {
      "review_id": "REVIEW-001",
      "case_id": "CASE-001",
      "control_id": "C26",
      "severity": "HIGH",
      "finding_text": "Example finding",
      "evidence_reference": "EVIDENCE-001"
    }
  ]
}
JSON
    echo
    echo "REAL HUMAN REVIEW GATE: BLOCKED"
    exit 1
fi

echo "SOURCE_DATASET: FOUND"

echo
echo "=== 3. VALIDATE DATA ORIGIN ==="

python3 - "$SOURCE" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])

data = json.loads(
    path.read_text(encoding="utf-8")
)

required = [
    "data_origin",
    "source_id",
    "period",
    "approved_by",
    "approval_reference",
    "records"
]

missing = [
    key for key in required
    if key not in data
]

if missing:
    print("MISSING_FIELDS:", ",".join(missing))
    raise SystemExit(1)

if data["data_origin"] != "APPROVED_OPERATIONAL":
    print(
        "INVALID_DATA_ORIGIN:",
        data["data_origin"]
    )
    print(
        "EXPECTED: APPROVED_OPERATIONAL"
    )
    raise SystemExit(1)

if not isinstance(
    data["records"],
    list
):
    print("INVALID_RECORDS_FORMAT")
    raise SystemExit(1)

if len(data["records"]) == 0:
    print("NO_REVIEW_RECORDS")
    raise SystemExit(1)

for index, record in enumerate(
    data["records"],
    1
):
    required_record = [
        "review_id",
        "case_id",
        "control_id",
        "severity",
        "finding_text",
        "evidence_reference"
    ]

    missing_record = [
        key
        for key in required_record
        if key not in record
    ]

    if missing_record:
        print(
            f"RECORD_{index}_MISSING:",
            ",".join(missing_record)
        )
        raise SystemExit(1)

print("DATA_ORIGIN: APPROVED_OPERATIONAL")
print(
    "SOURCE_ID:",
    data["source_id"]
)
print(
    "PERIOD:",
    data["period"]
)
print(
    "APPROVED_BY:",
    data["approved_by"]
)
print(
    "APPROVAL_REFERENCE:",
    data["approval_reference"]
)
print(
    "RECORDS:",
    len(data["records"])
)
print("SOURCE_VALIDATION: PASS")
PY

echo
echo "=== 4. CREATE REAL HUMAN REVIEW REGISTER ==="

python3 - "$SOURCE" "$REGISTER" "$REVIEWER" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

source_path = Path(sys.argv[1])
register_path = Path(sys.argv[2])
reviewer = sys.argv[3]

source = json.loads(
    source_path.read_text(
        encoding="utf-8"
    )
)

records = []

for item in source["records"]:

    records.append({

        "review_id":
            item["review_id"],

        "case_id":
            item["case_id"],

        "control_id":
            item["control_id"],

        "severity":
            item["severity"],

        "finding_text":
            item["finding_text"],

        "evidence_reference":
            item["evidence_reference"],

        "review_status":
            "PENDING",

        "reviewer_id":
            reviewer,

        "reviewer_decision":
            None,

        "reviewer_comment":
            None,

        "evidence_sufficient":
            None,

        "reviewed_at":
            None
    })

output = {

    "pilot_version":
        "1.9",

    "review_mode":
        "REAL_HUMAN_REVIEW",

    "real_human_review":
        True,

    "data_origin":
        "APPROVED_OPERATIONAL",

    "source_id":
        source["source_id"],

    "period":
        source["period"],

    "approved_by":
        source["approved_by"],

    "approval_reference":
        source["approval_reference"],

    "created_at_utc":
        datetime.now(
            timezone.utc
        ).isoformat(),

    "reviewer_id":
        reviewer,

    "allowed_decisions": [
        "CONFIRMED",
        "EXPLAINABLE",
        "FALSE_POSITIVE",
        "INSUFFICIENT_EVIDENCE"
    ],

    "records":
        records
}

register_path.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(
    "REGISTER_CREATED:",
    register_path
)

print(
    "REVIEWER_ID:",
    reviewer
)

print(
    "REVIEW_RECORDS:",
    len(records)
)

PY

echo
echo "=== 5. CREATE CLI HUMAN REVIEW TOOL ==="

cat > "$REAL/review_cli_v1.py" <<'PY'
#!/usr/bin/env python3

import json
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REGISTER = (
    ROOT
    / "09_REAL_HUMAN_REVIEW"
    / "real_human_review_register.json"
)

ALLOWED = [
    "CONFIRMED",
    "EXPLAINABLE",
    "FALSE_POSITIVE",
    "INSUFFICIENT_EVIDENCE"
]


def save(data):

    REGISTER.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def review_record(record):

    print()
    print("=" * 60)

    print(
        "REVIEW ID:",
        record["review_id"]
    )

    print(
        "CASE ID:",
        record["case_id"]
    )

    print(
        "CONTROL:",
        record["control_id"]
    )

    print(
        "SEVERITY:",
        record["severity"]
    )

    print(
        "FINDING:",
        record["finding_text"]
    )

    print(
        "EVIDENCE:",
        record["evidence_reference"]
    )

    print()
    print(
        "DECISIONS:"
    )

    for index, value in enumerate(
        ALLOWED,
        1
    ):
        print(
            f"{index}. {value}"
        )

    while True:

        choice = input(
            "Decision [1-4]: "
        ).strip()

        if choice in {
            "1",
            "2",
            "3",
            "4"
        }:
            break

        print(
            "Invalid decision."
        )

    decision = ALLOWED[
        int(choice) - 1
    ]

    while True:

        evidence = input(
            "Evidence sufficient? [y/n]: "
        ).strip().lower()

        if evidence in {
            "y",
            "n"
        }:
            break

        print(
            "Enter y or n."
        )

    comment = input(
        "Reviewer comment: "
    ).strip()

    if not comment:

        print(
            "Reviewer comment is required."
        )

        comment = input(
            "Reviewer comment: "
        ).strip()

    record[
        "review_status"
    ] = "REVIEWED"

    record[
        "reviewer_decision"
    ] = decision

    record[
        "reviewer_comment"
    ] = comment

    record[
        "evidence_sufficient"
    ] = (
        evidence == "y"
    )

    record[
        "reviewed_at"
    ] = datetime.now(
        timezone.utc
    ).isoformat()

    print()
    print(
        "REVIEW SAVED:",
        record["review_id"]
    )


def main():

    if not REGISTER.exists():

        raise SystemExit(
            "REVIEW REGISTER NOT FOUND"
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

    print()
    print(
        "A18 KTJ REAL HUMAN REVIEW v1.9"
    )

    print(
        "REAL HUMAN REVIEW:",
        data.get(
            "real_human_review"
        )
    )

    print(
        "DATA ORIGIN:",
        data.get(
            "data_origin"
        )
    )

    print(
        "REVIEWER:",
        data.get(
            "reviewer_id"
        )
    )

    print(
        "TOTAL RECORDS:",
        len(records)
    )

    for record in records:

        if (
            record.get(
                "review_status"
            )
            == "REVIEWED"
        ):
            continue

        review_record(
            record
        )

        save(
            data
        )

        print()

        continue_review = input(
            "Continue reviewing? [y/n]: "
        ).strip().lower()

        if continue_review != "y":

            break

    reviewed = sum(
        1
        for record in records
        if record.get(
            "review_status"
        )
        == "REVIEWED"
    )

    print()
    print(
        "REVIEWED:",
        reviewed
    )

    print(
        "PENDING:",
        len(records)
        - reviewed
    )

    save(
        data
    )


if __name__ == "__main__":
    main()

PY

chmod +x \
  "$REAL/review_cli_v1.py"

echo
echo "=== 6. CREATE REAL HUMAN REVIEW ANALYTICS ==="

cat > "$REAL/real_human_review_analytics_v1.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REAL = (
    ROOT
    / "09_REAL_HUMAN_REVIEW"
)

REPORTS = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "reports"
)

REGISTER = (
    REAL
    / "real_human_review_register.json"
)

ANALYTICS = (
    REAL
    / "real_human_review_analytics.json"
)

REPORT = (
    REPORTS
    / "REAL_HUMAN_REVIEW_GATE_REPORT.md"
)

ALLOWED = {
    "CONFIRMED",
    "EXPLAINABLE",
    "FALSE_POSITIVE",
    "INSUFFICIENT_EVIDENCE"
}


def main():

    data = json.loads(
        REGISTER.read_text(
            encoding="utf-8"
        )
    )

    if data.get(
        "data_origin"
    ) != "APPROVED_OPERATIONAL":

        raise SystemExit(
            "BLOCKED: DATA ORIGIN IS NOT APPROVED_OPERATIONAL"
        )

    if data.get(
        "real_human_review"
    ) is not True:

        raise SystemExit(
            "BLOCKED: REAL HUMAN REVIEW FLAG INVALID"
        )

    records = data.get(
        "records",
        []
    )

    total = len(
        records
    )

    reviewed_records = [
        record
        for record in records
        if record.get(
            "review_status"
        ) == "REVIEWED"
    ]

    reviewed = len(
        reviewed_records
    )

    pending = (
        total
        - reviewed
    )

    decisions = Counter()

    evidence_complete = 0

    invalid = []

    for record in reviewed_records:

        decision = record.get(
            "reviewer_decision"
        )

        if decision not in ALLOWED:

            invalid.append(
                record.get(
                    "review_id"
                )
            )

            continue

        decisions[
            decision
        ] += 1

        if record.get(
            "evidence_sufficient"
        ) is True:

            evidence_complete += 1

    if invalid:

        raise SystemExit(
            "INVALID REVIEW DECISIONS: "
            + ",".join(invalid)
        )

    false_positive = decisions[
        "FALSE_POSITIVE"
    ]

    confirmed = decisions[
        "CONFIRMED"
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

        "APPROVED_DATA_SOURCE":
            data.get(
                "data_origin"
            )
            == "APPROVED_OPERATIONAL",

        "REAL_HUMAN_REVIEW_ENABLED":
            data.get(
                "real_human_review"
            ) is True,

        "REVIEWER_IDENTIFIED":
            bool(
                data.get(
                    "reviewer_id"
                )
            ),

        "ALL_RECORDS_REVIEWED":
            total > 0
            and pending == 0,

        "VALID_DECISIONS":
            len(invalid) == 0,

        "EVIDENCE_COMPLETENESS":
            evidence_completeness >= 90,
    }

    operational_go = all(
        gates.values()
    )

    status = (
        "OPERATIONAL_GO"
        if operational_go
        else "OPERATIONAL_NO_GO"
    )

    output = {

        "pilot_version":
            "1.9",

        "timestamp_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "data_origin":
            "APPROVED_OPERATIONAL",

        "real_human_review":
            True,

        "reviewer_id":
            data.get(
                "reviewer_id"
            ),

        "source_id":
            data.get(
                "source_id"
            ),

        "period":
            data.get(
                "period"
            ),

        "total_records":
            total,

        "reviewed_records":
            reviewed,

        "pending_records":
            pending,

        "decision_distribution":
            dict(
                decisions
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

        "gates":
            gates,

        "operational_decision":
            status,

        "production_authorization":
            False,

        "production_db_write":
            False,

        "telegram_send":
            False,

        "automated_operational_decision":
            False
    }

    ANALYTICS.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    lines = [

        "# A18 KTJ REAL HUMAN REVIEW GATE v1.9",

        "",

        "## EXECUTIVE STATUS",

        "",

        f"**OPERATIONAL DECISION:** {status}",

        f"**REAL HUMAN REVIEW:** TRUE",

        "**DATA ORIGIN:** APPROVED_OPERATIONAL",

        f"**REVIEWER:** {data.get('reviewer_id')}",

        f"**SOURCE ID:** {data.get('source_id')}",

        f"**PERIOD:** {data.get('period')}",

        "",

        "## REVIEW METRICS",

        "",

        f"- Total records: {total}",

        f"- Reviewed: {reviewed}",

        f"- Pending: {pending}",

        f"- Confirmed: {confirmed}",

        f"- False Positive: {false_positive}",

        f"- False Positive Rate: "
        f"{false_positive_rate:.2f}%",

        f"- Confirmation Rate: "
        f"{confirmation_rate:.2f}%",

        f"- Evidence Completeness: "
        f"{evidence_completeness:.2f}%",

        "",

        "## GO / NO-GO GATES",

        ""
    ]

    for name, passed in gates.items():

        lines.append(
            f"- "
            f"{'PASS' if passed else 'FAIL'}"
            f" — {name}"
        )

    lines += [

        "",

        "## IMPORTANT",

        "",

        "This gate evaluates reviewed operational findings.",

        "It does not authorize autonomous production operation.",

        "Production activation requires a separate approval gate.",

        "",

        "## SAFETY",

        "",

        "PRODUCTION_SEND: BLOCKED",

        "TELEGRAM_SEND: NOT_EXECUTED",

        "PRODUCTION_JOURNAL: NOT_MODIFIED",

        "AUTOMATED_OPERATIONAL_DECISION: DISABLED",

        "PRODUCTION_AUTHORIZATION: BLOCKED",

    ]

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print()
    print(
        "REAL_HUMAN_REVIEW_GATE:",
        "PASS"
        if operational_go
        else "FAIL"
    )

    print(
        "OPERATIONAL_DECISION:",
        status
    )

    print(
        "TOTAL:",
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


if __name__ == "__main__":
    main()

PY

chmod +x \
  "$REAL/real_human_review_analytics_v1.py"

echo
echo "============================================================"
echo " A18 KTJ REAL HUMAN REVIEW GATE v1.9 READY"
echo "============================================================"

echo
echo "SOURCE:"
echo "$SOURCE"

echo
echo "REGISTER:"
echo "$REGISTER"

echo
echo "CLI:"
echo "$REAL/review_cli_v1.py"

echo
echo "ANALYTICS:"
echo "$REAL/real_human_review_analytics_v1.py"

echo
echo "IMPORTANT:"
echo "1. Add APPROVED_OPERATIONAL dataset."
echo "2. Run this setup again."
echo "3. Start manual review."
echo "4. Run analytics after review."

echo
echo "SAFETY:"
echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "PRODUCTION_AUTHORIZATION: BLOCKED"

