#!/usr/bin/env python3

"""
A18 OS — Trace Provenance Gate v2.1

Проверяет происхождение execution traces.

ВАЖНО:
- traces не изменяются;
- новые traces не создаются;
- synthetic/test/demo/mock/sample данные не принимаются;
- SQLite не используется;
- production/Telegram не активируются.
"""

import argparse
import json
from pathlib import Path


BASE_DIR = Path("data/market_validation")
TRACE_FILE = BASE_DIR / "process_execution_traces.json"

FORBIDDEN_MARKERS = (
    "TEST",
    "DEMO",
    "MOCK",
    "SAMPLE",
    "FAKE",
    "DUMMY",
)


def load_traces():
    if not TRACE_FILE.exists():
        raise SystemExit(
            f"ERROR: trace file not found: {TRACE_FILE}"
        )

    try:
        data = json.loads(
            TRACE_FILE.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError:
        raise SystemExit(
            f"ERROR: invalid JSON: {TRACE_FILE}"
        )

    if not isinstance(data, list):
        raise SystemExit(
            "ERROR: trace file must contain a list"
        )

    return data


def marker_hits(value):
    value = str(value or "").upper()

    return [
        marker
        for marker in FORBIDDEN_MARKERS
        if marker in value
    ]


def audit_trace(trace):
    trace_id = trace.get("trace_id")
    application_id = trace.get("application_id")
    events = trace.get("events", [])

    hits = []

    for value_name, value in (
        ("trace_id", trace_id),
        ("application_id", application_id),
    ):
        found = marker_hits(value)

        if found:
            hits.append(
                {
                    "field": value_name,
                    "markers": found,
                }
            )

    if not trace_id:
        hits.append(
            {
                "field": "trace_id",
                "error": "MISSING",
            }
        )

    if not application_id:
        hits.append(
            {
                "field": "application_id",
                "error": "MISSING",
            }
        )

    if not events:
        hits.append(
            {
                "field": "events",
                "error": "EMPTY",
            }
        )

    completed = bool(
        events
        and events[-1].get("stage") == "COMPLETED"
    )

    return {
        "trace_id": trace_id,
        "application_id": application_id,
        "events": len(events),
        "completed": completed,
        "provenance_status": (
            "REJECTED"
            if hits
            else "UNVERIFIED"
        ),
        "issues": hits,
    }


def audit(traces):
    reports = [
        audit_trace(trace)
        for trace in traces
    ]

    rejected = [
        item
        for item in reports
        if item["provenance_status"] == "REJECTED"
    ]

    unverified = [
        item
        for item in reports
        if item["provenance_status"] == "UNVERIFIED"
    ]

    return {
        "version": "2.1",
        "total_traces": len(reports),
        "rejected_traces": len(rejected),
        "unverified_traces": len(unverified),
        "reports": reports,
        "governance": {
            "synthetic_data_allowed": False,
            "test_data_allowed": False,
            "automatic_approval": False,
            "systemic_claim_allowed": False,
        },
        "next_action": (
            "REVIEW_TRACE_PROVENANCE"
            if rejected or unverified
            else "RUN_INDEPENDENCE_GATE"
        ),
    }


def print_report(result):
    print("======================================")
    print("A18 TRACE PROVENANCE GATE — v2.1")
    print("======================================")

    print()
    print("=== DATASET ===")
    print(f"TOTAL TRACES: {result['total_traces']}")
    print(f"REJECTED TRACES: {result['rejected_traces']}")
    print(f"UNVERIFIED TRACES: {result['unverified_traces']}")

    print()

    for item in result["reports"]:
        print("TRACE")
        print(f"  TRACE ID: {item['trace_id']}")
        print(f"  APPLICATION ID: {item['application_id']}")
        print(f"  EVENTS: {item['events']}")
        print(f"  COMPLETED: {item['completed']}")
        print(
            f"  PROVENANCE: "
            f"{item['provenance_status']}"
        )

        if item["issues"]:
            print("  ISSUES:")
            for issue in item["issues"]:
                print(f"    {issue}")

        print()

    print("=== GOVERNANCE ===")
    print("SYNTHETIC DATA: BLOCKED")
    print("TEST DATA: BLOCKED")
    print("AUTOMATIC APPROVAL: BLOCKED")
    print("SYSTEMIC CLAIM: BLOCKED")

    print()
    print(
        f"NEXT ACTION: "
        f"{result['next_action']}"
    )

    print()
    print("=== DATA SAFETY ===")
    print("TRACE FILE: READ-ONLY")
    print("NEW TRACES: NOT CREATED")
    print("SQLITE: NOT USED")
    print("PRODUCTION: NOT ACTIVATED")
    print("TELEGRAM: NOT ACTIVATED")


def main():
    parser = argparse.ArgumentParser(
        description="A18 Trace Provenance Gate v2.1"
    )

    parser.add_argument(
        "--json",
        action="store_true",
    )

    args = parser.parse_args()

    traces = load_traces()
    result = audit(traces)

    if args.json:
        print(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    print_report(result)


if __name__ == "__main__":
    main()
