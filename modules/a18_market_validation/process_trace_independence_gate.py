#!/usr/bin/env python3

"""
A18 OS — Real Trace Independence Gate v2.0

Назначение:
- проверка реальных завершённых execution traces;
- проверка уникальности trace_id;
- проверка независимости application_id;
- проверка повторяемости переходов;
- блокировка systemic claim до достижения доказательного порога.

ВАЖНО:
- synthetic traces НЕ создаются;
- process_execution_traces.json НЕ изменяется;
- process_management_decisions.jsonl НЕ изменяется;
- process_human_reviews.jsonl НЕ изменяется;
- SQLite НЕ используется;
- production/Telegram НЕ активируются.
"""

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


BASE_DIR = Path("data/market_validation")
TRACE_FILE = BASE_DIR / "process_execution_traces.json"

MIN_COMPLETED_TRACES = 3
MIN_INDEPENDENT_APPLICATIONS = 3
MIN_TRANSITION_SAMPLES = 3
MAX_DUPLICATE_TRACE_RATIO = 0.0


def parse_time(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def duration_seconds(start, end):
    return round(
        (
            parse_time(end) - parse_time(start)
        ).total_seconds(),
        2,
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


def completed_traces(traces):
    return [
        trace
        for trace in traces
        if trace.get("trace_id")
        and trace.get("application_id")
        and trace.get("events")
        and trace["events"][-1].get("stage") == "COMPLETED"
    ]


def transition_key(from_stage, to_stage):
    return f"{from_stage}->{to_stage}"


def build_transition_samples(traces):
    groups = defaultdict(list)

    for trace in traces:
        events = trace.get("events", [])

        for index in range(len(events) - 1):
            current = events[index]
            nxt = events[index + 1]

            try:
                duration = duration_seconds(
                    current["timestamp"],
                    nxt["timestamp"],
                )
            except Exception:
                continue

            key = transition_key(
                current.get("stage"),
                nxt.get("stage"),
            )

            groups[key].append(
                {
                    "trace_id": trace["trace_id"],
                    "application_id": trace["application_id"],
                    "duration_seconds": duration,
                }
            )

    return groups


def audit(traces):
    completed = completed_traces(traces)

    trace_ids = [
        trace["trace_id"]
        for trace in completed
    ]

    application_ids = [
        trace["application_id"]
        for trace in completed
    ]

    unique_trace_ids = set(trace_ids)
    unique_application_ids = set(application_ids)

    duplicate_trace_count = (
        len(trace_ids) - len(unique_trace_ids)
    )

    duplicate_trace_ratio = (
        round(
            duplicate_trace_count
            / len(trace_ids)
            * 100,
            2,
        )
        if trace_ids
        else 0.0
    )

    transition_groups = build_transition_samples(
        completed
    )

    transition_report = []

    for transition, samples in transition_groups.items():
        unique_apps = {
            item["application_id"]
            for item in samples
        }

        transition_report.append(
            {
                "transition": transition,
                "samples": len(samples),
                "independent_applications": len(unique_apps),
                "application_ids": sorted(unique_apps),
            }
        )

    transition_report.sort(
        key=lambda item: (
            item["independent_applications"],
            item["samples"],
        ),
        reverse=True,
    )

    best_transition = (
        transition_report[0]
        if transition_report
        else None
    )

    enough_completed = (
        len(completed)
        >= MIN_COMPLETED_TRACES
    )

    enough_applications = (
        len(unique_application_ids)
        >= MIN_INDEPENDENT_APPLICATIONS
    )

    enough_transition_samples = (
        best_transition is not None
        and best_transition["samples"]
        >= MIN_TRANSITION_SAMPLES
    )

    no_duplicate_trace_ids = (
        duplicate_trace_ratio
        <= MAX_DUPLICATE_TRACE_RATIO
    )

    gate_allowed = all(
        [
            enough_completed,
            enough_applications,
            enough_transition_samples,
            no_duplicate_trace_ids,
        ]
    )

    if gate_allowed:
        status = "REVIEWABLE"
        next_action = "RUN_EVIDENCE_GATE"
    else:
        status = "NEED_MORE_EVIDENCE"
        next_action = "COLLECT_REAL_TRACES"

    return {
        "version": "2.0",
        "total_traces": len(traces),
        "completed_traces": len(completed),
        "unique_trace_ids": len(unique_trace_ids),
        "unique_application_ids": len(unique_application_ids),
        "duplicate_trace_count": duplicate_trace_count,
        "duplicate_trace_ratio_percent":
            duplicate_trace_ratio,
        "transition_groups":
            transition_report,
        "best_transition":
            best_transition,
        "criteria": {
            "minimum_completed_traces":
                MIN_COMPLETED_TRACES,
            "minimum_independent_applications":
                MIN_INDEPENDENT_APPLICATIONS,
            "minimum_transition_samples":
                MIN_TRANSITION_SAMPLES,
            "maximum_duplicate_trace_ratio_percent":
                MAX_DUPLICATE_TRACE_RATIO,
        },
        "checks": {
            "completed_traces":
                enough_completed,
            "independent_applications":
                enough_applications,
            "transition_samples":
                enough_transition_samples,
            "trace_id_integrity":
                no_duplicate_trace_ids,
        },
        "gate": {
            "status": status,
            "systemic_claim_allowed":
                gate_allowed,
            "next_action": next_action,
        },
    }


def print_report(result):
    print("======================================")
    print("A18 REAL TRACE INDEPENDENCE GATE — v2.0")
    print("======================================")

    print()
    print("=== DATASET ===")
    print(
        f"TOTAL TRACES: "
        f"{result['total_traces']}"
    )
    print(
        f"COMPLETED TRACES: "
        f"{result['completed_traces']}"
    )
    print(
        f"UNIQUE TRACE IDs: "
        f"{result['unique_trace_ids']}"
    )
    print(
        f"UNIQUE APPLICATION IDs: "
        f"{result['unique_application_ids']}"
    )

    print()
    print("=== INTEGRITY ===")
    print(
        f"DUPLICATE TRACE COUNT: "
        f"{result['duplicate_trace_count']}"
    )
    print(
        f"DUPLICATE TRACE RATIO: "
        f"{result['duplicate_trace_ratio_percent']}%"
    )

    print()
    print("=== TRANSITION INDEPENDENCE ===")

    if result["transition_groups"]:
        for item in result["transition_groups"]:
            print()
            print(
                f"TRANSITION: "
                f"{item['transition']}"
            )
            print(
                f"SAMPLES: "
                f"{item['samples']}"
            )
            print(
                f"INDEPENDENT APPLICATIONS: "
                f"{item['independent_applications']}"
            )
    else:
        print("No completed transition data.")

    print()
    print("=== GATE CRITERIA ===")

    for name, value in result["checks"].items():
        print(
            f"{name}: "
            f"{'PASS' if value else 'BLOCKED'}"
        )

    print()
    print("=== GOVERNANCE ===")

    print(
        f"STATUS: "
        f"{result['gate']['status']}"
    )

    print(
        f"SYSTEMIC CLAIM ALLOWED: "
        f"{result['gate']['systemic_claim_allowed']}"
    )

    print(
        f"NEXT ACTION: "
        f"{result['gate']['next_action']}"
    )

    print()
    print("=== DATA SAFETY ===")
    print("EXECUTION TRACES: READ-ONLY")
    print("DECISION LEDGER: NOT MODIFIED")
    print("HUMAN REVIEW LEDGER: NOT MODIFIED")
    print("SYNTHETIC TRACES: NOT CREATED")
    print("SQLITE: NOT USED")
    print("PRODUCTION: NOT ACTIVATED")
    print("TELEGRAM: NOT ACTIVATED")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "A18 Real Trace Independence Gate v2.0"
        )
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON",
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
