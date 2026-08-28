#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION/CONTROL_ENGINE"
TESTS="$ROOT/06_TESTS"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.1"
echo " REGRESSION + QUALITY GATE"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$TESTS" "$REPORTS"

cat > "$TESTS/control_engine_quality_gate.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATASET = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "CONTROL_ENGINE"
    / "synthetic_dataset_v1.json"
)

RESULTS = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "CONTROL_ENGINE"
    / "control_results_v1.json"
)

REPORT = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "reports"
    / "CONTROL_ENGINE_QUALITY_REPORT.md"
)

EXPECTED = {
    "NORMAL": [],
    "OVERCONSUMPTION": ["C06", "C13"],
    "FUEL_SHORTAGE": [],
    "DUPLICATE_EVENT": ["C08"],
    "ORPHAN_DOCUMENT": ["C09"],
    "MISSING_DOCUMENT": ["C02", "C10"],
    "BALANCE_MISMATCH": ["C05"],
    "TELEMETRY_MISMATCH": ["C11"],
    "REPEATED_ANOMALY": ["C06", "C12", "C13"],
    "COMBINED_CRITICAL": [
        "C02",
        "C05",
        "C06",
        "C10",
        "C11",
        "C12",
        "C13",
    ],
}


def load_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


def control_ids(result):
    return {
        finding["control_id"]
        for finding in result.get("findings", [])
    }


def main():

    if not DATASET.exists():
        raise SystemExit(
            f"DATASET NOT FOUND: {DATASET}"
        )

    if not RESULTS.exists():
        raise SystemExit(
            f"RESULTS NOT FOUND: {RESULTS}"
        )

    dataset = load_json(DATASET)
    results_data = load_json(RESULTS)

    cases = dataset["cases"]
    results = results_data["results"]

    result_by_id = {
        item["case_id"]: item
        for item in results
    }

    total = len(cases)

    passed = 0
    failed = 0

    type_stats = defaultdict(
        lambda: {
            "total": 0,
            "detected": 0,
            "missed": 0,
            "unexpected": 0,
        }
    )

    false_positive_cases = []
    false_negative_cases = []

    for case in cases:

        case_id = case["case_id"]
        case_type = case["case_type"]

        result = result_by_id.get(case_id)

        stats = type_stats[case_type]
        stats["total"] += 1

        if result is None:

            failed += 1
            stats["missed"] += 1

            false_negative_cases.append({
                "case_id": case_id,
                "case_type": case_type,
                "reason": "RESULT_NOT_FOUND",
            })

            continue

        actual_controls = control_ids(result)

        expected_controls = set(
            EXPECTED.get(case_type, [])
        )

        if case_type == "NORMAL":

            if actual_controls:

                stats["unexpected"] += 1
                failed += 1

                false_positive_cases.append({
                    "case_id": case_id,
                    "unexpected_controls": sorted(
                        actual_controls
                    ),
                })

            else:

                passed += 1

            continue

        if expected_controls:

            missing = (
                expected_controls
                - actual_controls
            )

            unexpected = (
                actual_controls
                - expected_controls
            )

            if missing:

                stats["missed"] += 1

                false_negative_cases.append({
                    "case_id": case_id,
                    "case_type": case_type,
                    "missing_controls": sorted(
                        missing
                    ),
                })

            else:

                stats["detected"] += 1

            if unexpected:
                stats["unexpected"] += 1

            if not missing and not unexpected:
                passed += 1
            else:
                failed += 1

        else:

            # FUEL_SHORTAGE currently has no
            # dedicated control in v1.0.
            # This is a documented coverage gap.

            if actual_controls:

                stats["unexpected"] += 1

            else:

                stats["missed"] += 1

            false_negative_cases.append({
                "case_id": case_id,
                "case_type": case_type,
                "reason": (
                    "No dedicated fuel shortage "
                    "control in v1.0."
                ),
            })

            failed += 1

    normal_total = type_stats["NORMAL"]["total"]

    normal_false_positive = (
        type_stats["NORMAL"]["unexpected"]
    )

    false_positive_rate = (
        normal_false_positive
        / normal_total
        * 100
        if normal_total
        else 0
    )

    anomalous_total = (
        total - normal_total
    )

    anomalous_detected = sum(
        stats["detected"]
        for name, stats in type_stats.items()
        if name != "NORMAL"
    )

    recall = (
        anomalous_detected
        / anomalous_total
        * 100
        if anomalous_total
        else 0
    )

    detected_cases = sum(
        1
        for case in cases
        if (
            result_by_id.get(case["case_id"])
            and result_by_id[
                case["case_id"]
            ].get("findings")
        )
    )

    true_detected_cases = (
        detected_cases
        - normal_false_positive
    )

    precision = (
        true_detected_cases
        / detected_cases
        * 100
        if detected_cases
        else 0
    )

    gates = {
        "NORMAL_FALSE_POSITIVE_RATE": (
            false_positive_rate == 0
        ),
        "RECALL_ABOVE_90_PERCENT": (
            recall >= 90
        ),
        "PRECISION_ABOVE_90_PERCENT": (
            precision >= 90
        ),
        "ALL_EXPECTED_CONTROLS_COVERED": (
            len(false_negative_cases) == 0
        ),
    }

    overall_pass = all(
        gates.values()
    )

    lines = []

    lines.append(
        "# A18 KTJ CONTROL ENGINE v1.1"
    )
    lines.append(
        "# REGRESSION & QUALITY GATE"
    )
    lines.append("")

    lines.append("## EXECUTIVE STATUS")
    lines.append("")

    lines.append(
        f"**QUALITY GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
    )
    lines.append("**MODE:** SHADOW")
    lines.append("**DATA ORIGIN:** SYNTHETIC")
    lines.append("**TELEGRAM SEND:** NOT EXECUTED")
    lines.append("**PRODUCTION MUTATION:** NONE")
    lines.append("")

    lines.append("## CORE METRICS")
    lines.append("")

    lines.append(
        f"- Total cases: {total}"
    )
    lines.append(
        f"- Normal cases: {normal_total}"
    )
    lines.append(
        f"- Anomalous cases: {anomalous_total}"
    )
    lines.append(
        f"- Detected anomalous cases: "
        f"{anomalous_detected}"
    )
    lines.append(
        f"- Recall / Detection: "
        f"{recall:.2f}%"
    )
    lines.append(
        f"- False Positive Rate: "
        f"{false_positive_rate:.2f}%"
    )
    lines.append(
        f"- Case-level Precision: "
        f"{precision:.2f}%"
    )
    lines.append("")

    lines.append("## QUALITY GATES")
    lines.append("")

    for gate, passed_gate in gates.items():

        lines.append(
            f"- "
            f"{'PASS' if passed_gate else 'FAIL'}"
            f" — {gate}"
        )

    lines.append("")

    lines.append("## CASE TYPE COVERAGE")
    lines.append("")

    lines.append(
        "| Case Type | Total | Detected | Missed | Unexpected |"
    )
    lines.append(
        "|---|---:|---:|---:|---:|"
    )

    for case_type in sorted(type_stats):

        stats = type_stats[case_type]

        lines.append(
            f"| {case_type} | "
            f"{stats['total']} | "
            f"{stats['detected']} | "
            f"{stats['missed']} | "
            f"{stats['unexpected']} |"
        )

    lines.append("")

    lines.append("## FALSE POSITIVE REVIEW")
    lines.append("")

    if false_positive_cases:

        for item in false_positive_cases[:20]:

            lines.append(
                f"- {item}"
            )

    else:

        lines.append(
            "No NORMAL cases generated findings."
        )

    lines.append("")

    lines.append(
        "## FALSE NEGATIVE / COVERAGE REVIEW"
    )
    lines.append("")

    if false_negative_cases:

        for item in false_negative_cases[:30]:

            lines.append(
                f"- {item}"
            )

    else:

        lines.append(
            "No expected detections were missed."
        )

    lines.append("")

    lines.append("## IMPORTANT FINDING")
    lines.append("")

    lines.append(
        "FUEL_SHORTAGE currently has no dedicated "
        "control in Control Engine v1.0."
    )

    lines.append("")

    lines.append(
        "This is a CONTROL COVERAGE GAP, not "
        "evidence of operational failure."
    )

    lines.append("")

    lines.append(
        "A future C26 control should distinguish:"
    )

    lines.append("")
    lines.append("FUEL_SHORTAGE")
    lines.append("from")
    lines.append("FUEL_BALANCE_DEVIATION")
    lines.append("from")
    lines.append("DOCUMENTATION_GAP")

    lines.append("")

    lines.append("## DECISION")
    lines.append("")

    if overall_pass:

        lines.append(
            "QUALITY GATE PASSED."
        )

    else:

        lines.append(
            "QUALITY GATE NOT PASSED."
        )

        lines.append(
            "Production deployment remains BLOCKED."
        )

    lines.append("")

    lines.append("## SAFETY")
    lines.append("")
    lines.append(
        "No Telegram API call executed."
    )
    lines.append(
        "No production journal mutation."
    )
    lines.append(
        "No production send enabled."
    )

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        "QUALITY_GATE:",
        "PASS" if overall_pass else "FAIL",
    )

    print(
        "RECALL:",
        f"{recall:.2f}%",
    )

    print(
        "FALSE_POSITIVE_RATE:",
        f"{false_positive_rate:.2f}%",
    )

    print(
        "PRECISION:",
        f"{precision:.2f}%",
    )

    print(
        "PASSED_CASE_CHECKS:",
        passed,
    )

    print(
        "FAILED_CASE_CHECKS:",
        failed,
    )

    print(
        "REPORT:",
        REPORT,
    )


if __name__ == "__main__":
    main()

PY

chmod +x "$TESTS/control_engine_quality_gate.py"

echo
echo "=== RUN QUALITY GATE ==="

python3 \
  "$TESTS/control_engine_quality_gate.py"

echo
echo "=== VERIFY ==="

ls -lh \
  "$TESTS/control_engine_quality_gate.py" \
  "$REPORTS/CONTROL_ENGINE_QUALITY_REPORT.md"

echo
echo "=== SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "DATA_ORIGIN: SYNTHETIC"

echo
echo "============================================================"
echo " A18 KTJ QUALITY GATE v1.1 COMPLETE"
echo "============================================================"
