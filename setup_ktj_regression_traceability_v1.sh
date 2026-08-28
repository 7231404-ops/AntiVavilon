#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="A18_KTJ_EVIDENCE_PACK"
BASE="$ROOT/05_A18_IMPLEMENTATION/CONTROL_ENGINE"
TESTS="$ROOT/06_TESTS"
REPORTS="$ROOT/05_A18_IMPLEMENTATION/reports"

echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.3"
echo " REGRESSION + EVIDENCE TRACEABILITY"
echo " MODE: SHADOW / READ_ONLY / NO SEND"
echo "============================================================"

mkdir -p "$TESTS" "$REPORTS"

cat > "$TESTS/control_engine_regression_traceability_v1.py" <<'PY'
#!/usr/bin/env python3

import json
from collections import Counter, defaultdict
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
    / "REGRESSION_TRACEABILITY_REPORT.md"
)


EXPECTED_CONTROLS = {
    "NORMAL": [],
    "OVERCONSUMPTION": ["C06", "C13"],
    "FUEL_SHORTAGE": ["C26"],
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
        for finding in result.get(
            "findings",
            []
        )
    }


def check_traceability(case, result):

    errors = []

    event = case.get(
        "event",
        {}
    )

    document = case.get(
        "document",
        {}
    )

    chain = result.get(
        "evidence_chain",
        {}
    )

    if chain.get(
        "source"
    ) != "SYNTHETIC_DATASET":

        errors.append(
            "INVALID_SOURCE"
        )

    if chain.get(
        "event_id"
    ) != event.get(
        "event_id"
    ):

        errors.append(
            "EVENT_ID_MISMATCH"
        )

    if chain.get(
        "document_id"
    ) != document.get(
        "document_id"
    ):

        errors.append(
            "DOCUMENT_ID_MISMATCH"
        )

    result_controls = set(
        chain.get(
            "control_results",
            []
        )
    )

    actual_controls = control_ids(
        result
    )

    if result_controls != actual_controls:

        errors.append(
            "CONTROL_CHAIN_MISMATCH"
        )

    if result.get(
        "findings"
    ):

        if not result.get(
            "human_review_required"
        ):

            errors.append(
                "HUMAN_REVIEW_NOT_REQUIRED"
            )

        if chain.get(
            "decision"
        ) != "HUMAN_REVIEW":

            errors.append(
                "INVALID_DECISION"
            )

    else:

        if result.get(
            "human_review_required"
        ):

            errors.append(
                "FALSE_HUMAN_REVIEW_FLAG"
            )

    return errors


def main():

    if not DATASET.exists():
        raise SystemExit(
            f"DATASET NOT FOUND: {DATASET}"
        )

    if not RESULTS.exists():
        raise SystemExit(
            f"RESULTS NOT FOUND: {RESULTS}"
        )

    dataset = load_json(
        DATASET
    )

    results_data = load_json(
        RESULTS
    )

    cases = dataset.get(
        "cases",
        []
    )

    results = results_data.get(
        "results",
        []
    )

    result_by_id = {
        item["case_id"]: item
        for item in results
    }

    total = len(
        cases
    )

    tests = Counter()

    failures = []

    control_coverage = Counter()

    type_stats = defaultdict(
        lambda: {
            "total": 0,
            "pass": 0,
            "fail": 0,
        }
    )

    # ========================================================
    # TEST 1 — RESULT COUNT
    # ========================================================

    tests["RESULT_COUNT"] = (
        len(results) == total
    )

    # ========================================================
    # TEST 2 — UNIQUE CASE IDS
    # ========================================================

    case_ids = [
        item["case_id"]
        for item in results
    ]

    tests["UNIQUE_RESULT_IDS"] = (
        len(case_ids)
        == len(set(case_ids))
    )

    # ========================================================
    # TEST 3 — DATA ORIGIN
    # ========================================================

    tests["DATA_ORIGIN_SYNTHETIC"] = (
        dataset.get(
            "data_origin"
        ) == "SYNTHETIC"
        and results_data.get(
            "data_origin"
        ) == "SYNTHETIC"
    )

    # ========================================================
    # TEST 4 — ENGINE MODE
    # ========================================================

    tests["ENGINE_SHADOW_MODE"] = (
        results_data.get(
            "mode"
        ) == "SHADOW"
    )

    # ========================================================
    # TEST 5 — CASE-LEVEL REGRESSION
    # ========================================================

    for case in cases:

        case_id = case[
            "case_id"
        ]

        case_type = case[
            "case_type"
        ]

        stats = type_stats[
            case_type
        ]

        stats[
            "total"
        ] += 1

        result = result_by_id.get(
            case_id
        )

        if result is None:

            stats[
                "fail"
            ] += 1

            failures.append({
                "case_id": case_id,
                "test": "CASE_RESULT_EXISTS",
                "error": "RESULT_NOT_FOUND",
            })

            continue

        actual = control_ids(
            result
        )

        expected = set(
            EXPECTED_CONTROLS.get(
                case_type,
                []
            )
        )

        if actual != expected:

            stats[
                "fail"
            ] += 1

            failures.append({
                "case_id": case_id,
                "case_type": case_type,
                "test": "CONTROL_EXPECTATION",
                "expected": sorted(
                    expected
                ),
                "actual": sorted(
                    actual
                ),
            })

        else:

            stats[
                "pass"
            ] += 1

        # ====================================================
        # TEST 6 — TRACEABILITY
        # ====================================================

        trace_errors = check_traceability(
            case,
            result
        )

        if trace_errors:

            failures.append({
                "case_id": case_id,
                "test": "EVIDENCE_TRACEABILITY",
                "errors": trace_errors,
            })

        # ====================================================
        # CONTROL COVERAGE
        # ====================================================

        for control in actual:

            control_coverage[
                control
            ] += 1

    tests[
        "ALL_CASE_EXPECTATIONS"
    ] = (
        len(
            failures
        ) == 0
    )

    # ========================================================
    # TEST 7 — ALL FINDINGS HAVE CONTROL IDS
    # ========================================================

    missing_control_id = []

    for result in results:

        for finding in result.get(
            "findings",
            []
        ):

            if not finding.get(
                "control_id"
            ):

                missing_control_id.append(
                    result[
                        "case_id"
                    ]
                )

    tests[
        "ALL_FINDINGS_HAVE_CONTROL_ID"
    ] = (
        len(
            missing_control_id
        ) == 0
    )

    # ========================================================
    # TEST 8 — ALL FINDINGS HAVE SEVERITY
    # ========================================================

    missing_severity = []

    for result in results:

        for finding in result.get(
            "findings",
            []
        ):

            if not finding.get(
                "severity"
            ):

                missing_severity.append(
                    result[
                        "case_id"
                    ]
                )

    tests[
        "ALL_FINDINGS_HAVE_SEVERITY"
    ] = (
        len(
            missing_severity
        ) == 0
    )

    # ========================================================
    # TEST 9 — ALL FINDINGS HAVE CLASSIFICATION
    # ========================================================

    missing_classification = []

    for result in results:

        for finding in result.get(
            "findings",
            []
        ):

            if not finding.get(
                "classification"
            ):

                missing_classification.append(
                    result[
                        "case_id"
                    ]
                )

    tests[
        "ALL_FINDINGS_HAVE_CLASSIFICATION"
    ] = (
        len(
            missing_classification
        ) == 0
    )

    # ========================================================
    # TEST 10 — HUMAN REVIEW CONSISTENCY
    # ========================================================

    human_review_errors = []

    for result in results:

        has_findings = bool(
            result.get(
                "findings"
            )
        )

        human_review = result.get(
            "human_review_required"
        )

        if has_findings != human_review:

            human_review_errors.append(
                result[
                    "case_id"
                ]
            )

    tests[
        "HUMAN_REVIEW_CONSISTENCY"
    ] = (
        len(
            human_review_errors
        ) == 0
    )

    # ========================================================
    # TEST 11 — EVIDENCE CHAIN COMPLETENESS
    # ========================================================

    evidence_errors = []

    for result in results:

        chain = result.get(
            "evidence_chain",
            {}
        )

        required = [
            "source",
            "control_results",
            "decision",
        ]

        for field in required:

            if field not in chain:

                evidence_errors.append({
                    "case_id": result[
                        "case_id"
                    ],
                    "missing": field,
                })

    tests[
        "EVIDENCE_CHAIN_COMPLETE"
    ] = (
        len(
            evidence_errors
        ) == 0
    )

    # ========================================================
    # FINAL GATE
    # ========================================================

    overall_pass = all(
        tests.values()
    )

    # ========================================================
    # REPORT
    # ========================================================

    lines = []

    lines.append(
        "# A18 KTJ CONTROL ENGINE v1.3"
    )

    lines.append(
        "# REGRESSION + EVIDENCE TRACEABILITY"
    )

    lines.append("")

    lines.append(
        "## EXECUTIVE STATUS"
    )

    lines.append("")

    lines.append(
        f"**REGRESSION GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
    )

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
        "**PRODUCTION MUTATION:** NONE"
    )

    lines.append("")

    lines.append(
        "## TEST RESULTS"
    )

    lines.append("")

    for name, passed_test in tests.items():

        lines.append(
            f"- "
            f"{'PASS' if passed_test else 'FAIL'}"
            f" — {name}"
        )

    lines.append("")

    lines.append(
        "## CASE TYPE REGRESSION"
    )

    lines.append("")

    lines.append(
        "| Case Type | Total | Pass | Fail |"
    )

    lines.append(
        "|---|---:|---:|---:|"
    )

    for case_type in sorted(
        type_stats
    ):

        stats = type_stats[
            case_type
        ]

        lines.append(
            f"| {case_type} | "
            f"{stats['total']} | "
            f"{stats['pass']} | "
            f"{stats['fail']} |"
        )

    lines.append("")

    lines.append(
        "## CONTROL COVERAGE"
    )

    lines.append("")

    for control in sorted(
        control_coverage
    ):

        lines.append(
            f"- {control}: "
            f"{control_coverage[control]}"
        )

    lines.append("")

    lines.append(
        "## TRACEABILITY MODEL"
    )

    lines.append("")

    lines.append(
        "Source → Event → Document → "
        "Control → Finding → Risk → "
        "Human Review → Decision"
    )

    lines.append("")

    lines.append(
        "## FAILURES"
    )

    lines.append("")

    if failures:

        for item in failures[:50]:

            lines.append(
                f"- {item}"
            )

    else:

        lines.append(
            "No regression or traceability failures."
        )

    lines.append("")

    lines.append(
        "## DECISION"
    )

    lines.append("")

    if overall_pass:

        lines.append(
            "REGRESSION AND TRACEABILITY GATE PASSED."
        )

        lines.append(
            "System remains in SHADOW / READ_ONLY mode."
        )

    else:

        lines.append(
            "REGRESSION AND TRACEABILITY GATE FAILED."
        )

        lines.append(
            "Production deployment remains BLOCKED."
        )

    lines.append("")

    lines.append(
        "## SAFETY"
    )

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
        "REGRESSION_GATE:",
        "PASS"
        if overall_pass
        else "FAIL",
    )

    print(
        "TESTS_TOTAL:",
        len(tests),
    )

    print(
        "TESTS_PASSED:",
        sum(
            tests.values()
        ),
    )

    print(
        "TESTS_FAILED:",
        sum(
            not x
            for x in tests.values()
        ),
    )

    print(
        "FAILURES:",
        len(
            failures
        ),
    )

    print(
        "REPORT:",
        REPORT,
    )


if __name__ == "__main__":
    main()

PY

chmod +x "$TESTS/control_engine_regression_traceability_v1.py"

echo
echo "=== RUN REGRESSION + TRACEABILITY ==="

python3 \
  "$TESTS/control_engine_regression_traceability_v1.py"

echo
echo "=== VERIFY OUTPUT ==="

ls -lh \
  "$TESTS/control_engine_regression_traceability_v1.py" \
  "$REPORTS/REGRESSION_TRACEABILITY_REPORT.md"

echo
echo "=== FINAL SAFETY CHECK ==="

echo "PRODUCTION_SEND: BLOCKED"
echo "TELEGRAM_SEND: NOT_EXECUTED"
echo "PRODUCTION_JOURNAL: NOT_MODIFIED"
echo "DATA_ORIGIN: SYNTHETIC"

echo
echo "============================================================"
echo " A18 KTJ CONTROL ENGINE v1.3 COMPLETE"
echo "============================================================"

