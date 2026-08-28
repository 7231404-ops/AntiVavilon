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

    # C26 FUEL SHORTAGE
    #
    # A shortage candidate is not a violation.
    # It is a signal requiring operational review.
    #
    # Logic:
    # ISSUED FUEL < NORMATIVE FUEL
    #
    # This control is intentionally separate from:
    # C05 FUEL BALANCE
    # C02/C10 DOCUMENTATION GAP
    #
    issued = fuel.get(
        "issued_liters",
        0,
    )

    normative = fuel.get(
        "normative_consumption_liters",
        0,
    )

    if (
        normative > 0
        and issued < normative
    ):

        shortage_liters = (
            normative - issued
        )

        shortage_pct = (
            shortage_liters
            / normative
        ) * 100

        severity = (
            "HIGH"
            if shortage_pct >= 20
            else "MEDIUM"
        )

        add_finding(
            findings,
            "C26",
            severity,
            "FUEL_SHORTAGE_CANDIDATE",
            (
                f"Fuel issued below normative level: "
                f"{shortage_liters:.1f} liters "
                f"({shortage_pct:.1f}%). "
                f"Requires human review."
            ),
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
