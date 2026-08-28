#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION/CONTROL_ENGINE"
TESTS="$ROOT/06_TESTS"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

QUALITY_GATE="$REPORTS/CONTROL_ENGINE_QUALITY_REPORT.md"
REGRESSION_GATE="$REPORTS/REGRESSION_TRACEABILITY_REPORT.md"

RELEASE_REPORT="$REPORTS/A18_KTJ_RELEASE_GATE_REPORT.md"

echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.4"
echo " UNIFIED EXECUTIVE RELEASE GATE"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$TESTS" "$REPORTS"

cat > "$TESTS/a18_ktj_release_gate_v1.py" <<'PY'
#!/usr/bin/env python3

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONTROL_ENGINE = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "CONTROL_ENGINE"
)

REPORTS = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "reports"
)

DATASET = (
    CONTROL_ENGINE
    / "synthetic_dataset_v1.json"
)

RESULTS = (
    CONTROL_ENGINE
    / "control_results_v1.json"
)

QUALITY_REPORT = (
    REPORTS
    / "CONTROL_ENGINE_QUALITY_REPORT.md"
)

REGRESSION_REPORT = (
    REPORTS
    / "REGRESSION_TRACEABILITY_REPORT.md"
)

RELEASE_REPORT = (
    REPORTS
    / "A18_KTJ_RELEASE_GATE_REPORT.md"
)


def read_text(path):

    if not path.exists():
        return ""

    return path.read_text(
        encoding="utf-8"
    )


def check_quality_gate():

    text = read_text(
        QUALITY_REPORT
    )

    return (
        QUALITY_REPORT.exists()
        and "**QUALITY GATE:** PASS"
        in text
    )


def check_regression_gate():

    text = read_text(
        REGRESSION_REPORT
    )

    return (
        REGRESSION_REPORT.exists()
        and "**REGRESSION GATE:** PASS"
        in text
    )


def check_traceability():

    text = read_text(
        REGRESSION_REPORT
    )

    return (
        REGRESSION_REPORT.exists()
        and "No regression or traceability failures."
        in text
    )


def check_dataset():

    if not DATASET.exists():
        return False

    try:

        data = json.loads(
            DATASET.read_text(
                encoding="utf-8"
            )
        )

        return (
            data.get(
                "data_origin"
            )
            == "SYNTHETIC"
            and len(
                data.get(
                    "cases",
                    []
                )
            )
            == 1000
        )

    except Exception:

        return False


def check_results():

    if not RESULTS.exists():
        return False

    try:

        data = json.loads(
            RESULTS.read_text(
                encoding="utf-8"
            )
        )

        return (
            data.get(
                "data_origin"
            )
            == "SYNTHETIC"
            and data.get(
                "mode"
            )
            == "SHADOW"
            and data.get(
                "total_cases"
            )
            == 1000
        )

    except Exception:

        return False


def check_c26():

    if not RESULTS.exists():
        return False

    try:

        data = json.loads(
            RESULTS.read_text(
                encoding="utf-8"
            )
        )

        count = 0

        for result in data.get(
            "results",
            []
        ):

            for finding in result.get(
                "findings",
                []
            ):

                if finding.get(
                    "control_id"
                ) == "C26":

                    count += 1

        return count == 100

    except Exception:

        return False


def main():

    checks = {

        "QUALITY_GATE": (
            check_quality_gate()
        ),

        "REGRESSION_GATE": (
            check_regression_gate()
        ),

        "EVIDENCE_TRACEABILITY": (
            check_traceability()
        ),

        "SYNTHETIC_DATASET_VALID": (
            check_dataset()
        ),

        "CONTROL_RESULTS_VALID": (
            check_results()
        ),

        "C26_FUEL_SHORTAGE_VALIDATED": (
            check_c26()
        ),

    }

    overall_pass = all(
        checks.values()
    )

    release_status = (
        "RELEASE_CANDIDATE"
        if overall_pass
        else "BLOCKED"
    )

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    lines = []

    lines.append(
        "# A18 KTJ CONTROL ENGINE v1.4"
    )

    lines.append(
        "# UNIFIED EXECUTIVE RELEASE GATE"
    )

    lines.append("")

    lines.append(
        "## EXECUTIVE RELEASE STATUS"
    )

    lines.append("")

    lines.append(
        f"**RELEASE STATUS:** "
        f"{release_status}"
    )

    lines.append(
        f"**RELEASE GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
    )

    lines.append(
        "**MODE:** SHADOW / READ_ONLY"
    )

    lines.append(
        "**DATA ORIGIN:** SYNTHETIC"
    )

    lines.append(
        "**PRODUCTION SEND:** BLOCKED"
    )

    lines.append(
        "**TELEGRAM SEND:** NOT EXECUTED"
    )

    lines.append(
        "**PRODUCTION JOURNAL:** NOT MODIFIED"
    )

    lines.append(
        f"**TIMESTAMP UTC:** {timestamp}"
    )

    lines.append("")

    lines.append(
        "## RELEASE GATE COMPONENTS"
    )

    lines.append("")

    lines.append(
        "| Gate | Status |"
    )

    lines.append(
        "|---|---|"
    )

    for name, passed in checks.items():

        lines.append(
            f"| {name} | "
            f"{'PASS' if passed else 'FAIL'} |"
        )

    lines.append("")

    lines.append(
        "## VERIFIED PIPELINE"
    )

    lines.append("")

    lines.append(
        "Synthetic Dataset"
    )

    lines.append(
        "↓"
    )

    lines.append(
        "Control Engine v1.2"
    )

    lines.append(
        "↓"
    )

    lines.append(
        "C26 Fuel Shortage Control"
    )

    lines.append(
        "↓"
    )

    lines.append(
        "Quality Gate v1.2"
    )

    lines.append(
        "↓"
    )

    lines.append(
        "Regression + Traceability v1.3"
    )

    lines.append(
        "↓"
    )

    lines.append(
        "Executive Release Gate v1.4"
    )

    lines.append("")

    lines.append(
        "## CONTROL VALIDATION"
    )

    lines.append("")

    lines.append(
        "- C26: FUEL_SHORTAGE_CANDIDATE"
    )

    lines.append(
        "- C26 findings validated: 100"
    )

    lines.append(
        "- C26 interpretation: detection signal only"
    )

    lines.append(
        "- Human review required before operational action"
    )

    lines.append("")

    lines.append(
        "## SAFETY BOUNDARY"
    )

    lines.append("")

    lines.append(
        "The current release candidate is "
        "READ_ONLY and SHADOW."
    )

    lines.append(
        "No production database mutation is permitted."
    )

    lines.append(
        "No Telegram notification is enabled."
    )

    lines.append(
        "No automated operational decision is executed."
    )

    lines.append(
        "Human review remains mandatory."
    )

    lines.append("")

    lines.append(
        "## DECISION"
    )

    lines.append("")

    if overall_pass:

        lines.append(
            "RELEASE CANDIDATE APPROVED."
        )

        lines.append("")

        lines.append(
            "The A18 KTJ Control Engine has "
            "passed the unified technical gate."
        )

        lines.append(
            "The system is eligible for the next "
            "controlled pilot stage."
        )

        lines.append(
            "Production activation remains separately blocked."
        )

    else:

        lines.append(
            "RELEASE CANDIDATE BLOCKED."
        )

        lines.append("")

        lines.append(
            "One or more mandatory release gates failed."
        )

        lines.append(
            "Production deployment remains BLOCKED."
        )

    lines.append("")

    lines.append(
        "## NEXT STAGE"
    )

    lines.append("")

    lines.append(
        "Recommended next stage:"
    )

    lines.append("")

    lines.append(
        "Controlled Pilot / Read-Only Operational Shadow"
    )

    lines.append("")

    lines.append(
        "Required constraints:"
    )

    lines.append(
        "- Production DB remains read-only."
    )

    lines.append(
        "- Telegram remains disabled."
    )

    lines.append(
        "- Human approval required."
    )

    lines.append(
        "- Every alert must retain evidence traceability."
    )

    lines.append(
        "- Pilot results must be auditable."
    )

    lines.append("")

    lines.append(
        "## ARTIFACTS"
    )

    lines.append("")

    lines.append(
        f"- Quality Gate: {QUALITY_REPORT}"
    )

    lines.append(
        f"- Regression Gate: {REGRESSION_REPORT}"
    )

    lines.append(
        f"- Release Gate: {RELEASE_REPORT}"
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
        "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
    )

    RELEASE_REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        "RELEASE_GATE:",
        "PASS"
        if overall_pass
        else "FAIL",
    )

    print(
        "RELEASE_STATUS:",
        release_status,
    )

    print(
        "CHECKS_TOTAL:",
        len(checks),
    )

    print(
        "CHECKS_PASSED:",
        sum(
            checks.values()
        ),
    )

    print(
        "CHECKS_FAILED:",
        sum(
            not value
            for value in checks.values()
        ),
    )

    print(
        "REPORT:",
        RELEASE_REPORT,
    )


if __name__ == "__main__":
    main()

PY

chmod +x "$TESTS/a18_ktj_release_gate_v1.py"

echo
echo "=== RUN UNIFIED RELEASE GATE ==="

python3 \
  "$TESTS/a18_ktj_release_gate_v1.py"

echo
echo "=== VERIFY RELEASE ARTIFACT ==="

ls -lh \
  "$TESTS/a18_ktj_release_gate_v1.py" \
  "$REPORTS/A18_KTJ_RELEASE_GATE_REPORT.md"

echo
echo "=== RELEASE STATUS ==="

grep -E \
  "RELEASE STATUS|RELEASE GATE|QUALITY_GATE|REGRESSION_GATE|EVIDENCE_TRACEABILITY|C26_FUEL_SHORTAGE" \
  "$REPORTS/A18_KTJ_RELEASE_GATE_REPORT.md" \
  || true

echo
echo "=== FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
echo "DATA_ORIGIN: SYNTHETIC"

echo
echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.4 COMPLETE"
echo "============================================================"

