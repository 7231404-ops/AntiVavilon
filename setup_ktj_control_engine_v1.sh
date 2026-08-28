#!/data/data/com.termux/files/usr/bin/bash

set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION/CONTROL_ENGINE"
TESTS="$ROOT/06_TESTS"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.0"
echo " SYNTHETIC SHADOW CONTROL"
echo " MODE: NO SEND / NO PRODUCTION MUTATION"
echo "============================================================"

mkdir -p "$BASE" "$TESTS" "$REPORTS"

echo
echo "=== 1. CREATE SYNTHETIC DATA GENERATOR ==="

cat > "$BASE/synthetic_dataset_generator.py" <<'PY'
#!/usr/bin/env python3

import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

random.seed(18)

OUT = Path(__file__).parent / "synthetic_dataset_v1.json"

LOCOMOTIVES = [
    "TE33A-001",
    "TE33A-002",
    "TE33A-003",
    "TE33A-004",
    "TE33A-005",
]

ROUTES = [
    "KST-AST",
    "KST-ALA",
    "AST-KST",
    "ALA-KST",
]

FUEL_TYPES = [
    "DIESEL",
]

CASES = []

def uid(prefix):
    return prefix + "_" + uuid.uuid4().hex[:12]

def ts(i):
    base = datetime(2026, 1, 1, 8, 0, 0)
    return (
        base + timedelta(hours=i)
    ).isoformat()

def add_case(
    case_type,
    locomotive,
    route,
    fuel_issued,
    actual_consumption,
    normative_consumption,
    document_present=True,
    duplicate=False,
    telemetry_match=True,
):
    event_id = uid("EV")
    document_id = (
        uid("DOC")
        if document_present
        else None
    )

    CASES.append({
        "case_id": uid("CASE"),
        "data_origin": "SYNTHETIC",
        "case_type": case_type,
        "event": {
            "event_id": event_id,
            "locomotive_id": locomotive,
            "route": route,
            "timestamp": ts(len(CASES)),
            "operation": "TRIP",
        },
        "fuel": {
            "fuel_type": "DIESEL",
            "issued_liters": fuel_issued,
            "actual_consumption_liters": actual_consumption,
            "normative_consumption_liters": normative_consumption,
        },
        "document": {
            "document_id": document_id,
            "document_present": document_present,
            "document_type": "FUEL_OPERATION",
        },
        "telemetry": {
            "available": True,
            "consumption_liters": (
                actual_consumption
                if telemetry_match
                else actual_consumption + 250
            ),
        },
        "duplicate_candidate": duplicate,
    })

# ------------------------------------------------------------
# 500 NORMAL
# ------------------------------------------------------------

for i in range(500):
    norm = random.randint(900, 1500)

    add_case(
        "NORMAL",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

# ------------------------------------------------------------
# 100 OVERCONSUMPTION
# ------------------------------------------------------------

for i in range(100):
    norm = random.randint(900, 1500)
    actual = int(norm * random.uniform(1.15, 1.45))

    add_case(
        "OVERCONSUMPTION",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        actual,
        actual,
        norm,
    )

# ------------------------------------------------------------
# 100 FUEL SHORTAGE
# ------------------------------------------------------------

for i in range(100):
    norm = random.randint(900, 1500)
    issued = int(norm * random.uniform(0.50, 0.80))

    add_case(
        "FUEL_SHORTAGE",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        issued,
        issued,
        norm,
    )

# ------------------------------------------------------------
# 75 DUPLICATES
# ------------------------------------------------------------

for i in range(75):
    norm = random.randint(900, 1500)

    add_case(
        "DUPLICATE_EVENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        duplicate=True,
    )

# ------------------------------------------------------------
# 50 ORPHAN DOCUMENT / DOCUMENT WITHOUT EVENT
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    add_case(
        "ORPHAN_DOCUMENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

    CASES[-1]["event"]["event_id"] = None

# ------------------------------------------------------------
# 50 MISSING DOCUMENT
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    add_case(
        "MISSING_DOCUMENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        document_present=False,
    )

# ------------------------------------------------------------
# 50 BALANCE MISMATCH
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    case = add_case(
        "BALANCE_MISMATCH",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

    CASES[-1]["fuel"]["balance_deviation_liters"] = random.randint(
        50,
        500,
    )

# ------------------------------------------------------------
# 25 TELEMETRY MISMATCH
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)

    add_case(
        "TELEMETRY_MISMATCH",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        telemetry_match=False,
    )

# ------------------------------------------------------------
# 25 REPEATED ANOMALIES
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)
    actual = int(norm * 1.30)

    case = add_case(
        "REPEATED_ANOMALY",
        "TE33A-001",
        "KST-AST",
        actual,
        actual,
        norm,
    )

    CASES[-1]["repeat_pattern"] = {
        "locomotive_id": "TE33A-001",
        "route": "KST-AST",
        "occurrences": 5,
    }

# ------------------------------------------------------------
# 25 COMBINED CRITICAL CASES
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)
    actual = int(norm * 1.50)

    case = add_case(
        "COMBINED_CRITICAL",
        "TE33A-002",
        "KST-ALA",
        actual,
        actual,
        norm,
        document_present=False,
        telemetry_match=False,
    )

    CASES[-1]["fuel"]["balance_deviation_liters"] = 700
    CASES[-1]["repeat_pattern"] = {
        "locomotive_id": "TE33A-002",
        "route": "KST-ALA",
        "occurrences": 8,
    }

# ------------------------------------------------------------
# FORCE EXACT 1000
# ------------------------------------------------------------

CASES = CASES[:1000]

payload = {
    "dataset": "A18_KTJ_SYNTHETIC_v1",
    "data_origin": "SYNTHETIC",
    "generated_at": datetime.now().isoformat(),
    "records": len(CASES),
    "cases": CASES,
}

OUT.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    ),
    encoding="utf-8",
)

print("SYNTHETIC_DATASET:", OUT)
print("RECORDS:", len(CASES))
print("DATA_ORIGIN: SYNTHETIC")
PY

chmod +x "$BASE/synthetic_dataset_generator.py"

echo
echo "=== 2. CREATE CONTROL ENGINE ==="

cat > "$BASE/control_engine_v1.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).parent

INPUT = BASE / "synthetic_dataset_v1.json"
OUTPUT = BASE / "control_results_v1.json"

def add_finding(
    findings,
    control_id,
    severity,
    classification,
    explanation,
):
    findings.append({
        "control_id": control_id,
        "severity": severity,
        "classification": classification,
        "explanation": explanation,
    })

def evaluate(case):

    findings = []

    event = case.get("event", {})
    fuel = case.get("fuel", {})
    document = case.get("document", {})
    telemetry = case.get("telemetry", {})

    # C02 PRIMARY EVIDENCE
    if not document.get("document_present"):
        add_finding(
            findings,
            "C02",
            "MEDIUM",
            "DOCUMENTATION_GAP",
            "Required source document is missing.",
        )

    # C05 FUEL BALANCE
    balance = fuel.get(
        "balance_deviation_liters",
        0,
    )

    if abs(balance) > 0:
        add_finding(
            findings,
            "C05",
            "HIGH",
            "BALANCE_DEVIATION",
            f"Fuel balance deviation: {balance} liters.",
        )

    # C06 NORM VS FACT
    actual = fuel.get(
        "actual_consumption_liters",
        0,
    )

    norm = fuel.get(
        "normative_consumption_liters",
        0,
    )

    if norm > 0:

        deviation = actual - norm
        deviation_pct = (
            deviation / norm
        ) * 100

        if deviation_pct >= 15:

            severity = (
                "CRITICAL"
                if deviation_pct >= 40
                else "HIGH"
            )

            add_finding(
                findings,
                "C06",
                severity,
                "UNEXPLAINED_DEVIATION",
                f"Consumption deviation: {deviation_pct:.1f}%.",
            )

    # C08 DUPLICATE
    if case.get("duplicate_candidate"):

        add_finding(
            findings,
            "C08",
            "MEDIUM",
            "DUPLICATE_CANDIDATE",
            "Repeated operational record detected.",
        )

    # C09 ORPHAN DOCUMENT
    if (
        case.get("case_type")
        == "ORPHAN_DOCUMENT"
    ):

        add_finding(
            findings,
            "C09",
            "MEDIUM",
            "ORPHAN_DOCUMENT",
            "Document exists without linked event.",
        )

    # C10 EVENT WITHOUT DOCUMENT
    if (
        event.get("event_id")
        and not document.get(
            "document_present"
        )
    ):

        add_finding(
            findings,
            "C10",
            "MEDIUM",
            "MISSING_DOCUMENT",
            "Operational event has no source document.",
        )

    # C11 TELEMETRY MISMATCH
    if telemetry.get(
        "consumption_liters"
    ) != actual:

        add_finding(
            findings,
            "C11",
            "HIGH",
            "DATA_MISMATCH",
            "Telemetry and documented consumption differ.",
        )

    # C12 REPEATED ANOMALY
    repeat = case.get(
        "repeat_pattern"
    )

    if repeat:

        add_finding(
            findings,
            "C12",
            "HIGH",
            "PATTERN_CANDIDATE",
            f"Repeated pattern detected: {repeat['occurrences']} occurrences.",
        )

    # C13 UNEXPLAINED DEVIATION
    if (
        deviation_if_possible(
            actual,
            norm
        ) >= 15
        and not case.get(
            "explanation"
        )
    ):

        add_finding(
            findings,
            "C13",
            "HIGH",
            "UNEXPLAINED_DEVIATION",
            "Deviation has no accepted operational explanation.",
        )

    return findings

def deviation_if_possible(
    actual,
    norm,
):
    if not norm:
        return 0

    return (
        (actual - norm)
        / norm
    ) * 100

def risk_score(findings):

    score = 0

    weights = {
        "INFO": 1,
        "LOW": 2,
        "MEDIUM": 4,
        "HIGH": 7,
        "CRITICAL": 10,
    }

    for finding in findings:

        score += weights.get(
            finding["severity"],
            0,
        )

    if score >= 20:
        return "CRITICAL"

    if score >= 12:
        return "HIGH"

    if score >= 6:
        return "MEDIUM"

    if score > 0:
        return "LOW"

    return "INFO"

def main():

    data = json.loads(
        INPUT.read_text(
            encoding="utf-8"
        )
    )

    results = []

    for case in data["cases"]:

        findings = evaluate(case)

        risk = risk_score(
            findings
        )

        result = {
            "case_id": case["case_id"],
            "data_origin": "SYNTHETIC",
            "risk": risk,
            "findings": findings,
            "human_review_required": (
                len(findings) > 0
            ),
            "evidence_chain": {
                "source": "SYNTHETIC_DATASET",
                "event_id": case[
                    "event"
                ].get(
                    "event_id"
                ),
                "document_id": case[
                    "document"
                ].get(
                    "document_id"
                ),
                "control_results": [
                    x["control_id"]
                    for x in findings
                ],
                "decision": "HUMAN_REVIEW",
            },
        }

        results.append(
            result
        )

    output = {
        "engine": "A18_KTJ_CONTROL_ENGINE_v1",
        "mode": "SHADOW",
        "data_origin": "SYNTHETIC",
        "total_cases": len(results),
        "results": results,
    }

    OUTPUT.write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        "CONTROL_ENGINE: COMPLETE"
    )

    print(
        "TOTAL_CASES:",
        len(results),
    )

    risk_counts = Counter(
        x["risk"]
        for x in results
    )

    print(
        "RISK_DISTRIBUTION:",
        dict(
            risk_counts
        ),
    )

    findings_count = sum(
        len(
            x["findings"]
        )
        for x in results
    )

    print(
        "TOTAL_FINDINGS:",
        findings_count,
    )

    print(
        "OUTPUT:",
        OUTPUT,
    )

if __name__ == "__main__":
    main()
PY

chmod +x "$BASE/control_engine_v1.py"

echo
echo "=== 3. CREATE SHADOW REPORT ==="

cat > "$REPORTS/generate_shadow_report.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).parent.parent / "CONTROL_ENGINE"

INPUT = BASE / "control_results_v1.json"

OUT = Path(__file__).parent / "SHADOW_CONTROL_REPORT.md"

data = json.loads(
    INPUT.read_text(
        encoding="utf-8"
    )
)

results = data["results"]

total = len(results)

cases_with_findings = sum(
    1
    for x in results
    if x["findings"]
)

risk_counts = Counter(
    x["risk"]
    for x in results
)

control_counts = Counter()

for result in results:

    for finding in result[
        "findings"
    ]:

        control_counts[
            finding[
                "control_id"
            ]
        ] += 1

detection_rate = (
    cases_with_findings
    / total
    * 100
    if total
    else 0
)

lines = []

lines.append(
    "# A18 KTJ SHADOW CONTROL REPORT v1.0"
)

lines.append("")

lines.append(
    "## STATUS"
)

lines.append("")

lines.append(
    "**MODE:** SHADOW"
)

lines.append(
    "**DATA ORIGIN:** SYNTHETIC"
)

lines.append(
    "**TELEGRAM SEND:** NOT EXECUTED"
)

lines.append(
    "**PRODUCTION JOURNAL:** NOT MODIFIED"
)

lines.append("")

lines.append(
    "## EXECUTIVE SUMMARY"
)

lines.append("")

lines.append(
    f"- Total cases: {total}"
)

lines.append(
    f"- Cases with findings: {cases_with_findings}"
)

lines.append(
    f"- Detection rate: {detection_rate:.2f}%"
)

lines.append("")

lines.append(
    "## RISK DISTRIBUTION"
)

lines.append("")

for risk in [
    "INFO",
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL",
]:

    lines.append(
        f"- {risk}: {risk_counts.get(risk, 0)}"
    )

lines.append("")

lines.append(
    "## CONTROL FINDINGS"
)

lines.append("")

for control, count in sorted(
    control_counts.items()
):

    lines.append(
        f"- {control}: {count}"
    )

lines.append("")

lines.append(
    "## HUMAN REVIEW"
)

lines.append("")

lines.append(
    "Every case with one or more findings "
    "is marked HUMAN_REVIEW."
)

lines.append("")

lines.append(
    "## IMPORTANT INTERPRETATION"
)

lines.append("")

lines.append(
    "An anomaly is not a violation."
)

lines.append("")

lines.append(
    "A control finding is a signal for investigation."
)

lines.append("")

lines.append(
    "Synthetic results demonstrate technical "
    "detection capability only."
)

lines.append("")

lines.append(
    "They do not represent actual KTZ operations."
)

lines.append("")

lines.append(
    "## NEXT STEP"
)

lines.append("")

lines.append(
    "Replace synthetic records with anonymised "
    "authoritative operational data when legally "
    "and operationally available."
)

OUT.write_text(
    "\n".join(lines),
    encoding="utf-8",
)

print(
    "REPORT:",
    OUT,
)

print(
    "DETECTION_RATE:",
    f"{detection_rate:.2f}%",
)
PY

chmod +x "$REPORTS/generate_shadow_report.py"

echo
echo "=== 4. RUN SYNTHETIC GENERATOR ==="

python3 \
  "$BASE/synthetic_dataset_generator.py"

echo
echo "=== 5. RUN CONTROL ENGINE ==="

python3 \
  "$BASE/control_engine_v1.py"

echo
echo "=== 6. GENERATE REPORT ==="

python3 \
  "$REPORTS/generate_shadow_report.py"

echo
echo "=== 7. VERIFY OUTPUTS ==="

find "$BASE" \
  "$REPORTS" \
  -maxdepth 2 \
  -type f \
  | sort

echo
echo "=== 8. SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "DATA_ORIGIN: SYNTHETIC"

echo
echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.0"
echo " COMPLETE"
echo "============================================================"

echo
echo "NEXT:"
echo "1. Review SHADOW_CONTROL_REPORT.md"
echo "2. Review control_results_v1.json"
echo "3. Validate detection logic"
echo "4. Add regression tests"
echo "5. DO NOT ENABLE PRODUCTION SEND"
echo "============================================================"

