#!/usr/bin/env python3

"""
A18 OS — Process Control Loop v1.6

Closed-loop management analysis:

TRACE
  -> PATTERN
  -> SYSTEMIC SIGNAL
  -> DECISION
  -> ACTION
  -> FOLLOW-UP MEASUREMENT
  -> IMPROVED / NOT_IMPROVED

READ-ONLY:
- process_execution_traces.json is never modified
- process_management_decisions.jsonl is never modified
- no SQLite
- no secrets
"""

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


BASE_DIR = Path("data/market_validation")
TRACE_FILE = BASE_DIR / "process_execution_traces.json"


MIN_SYSTEMIC_SAMPLES = 3
SUCCESS_AVERAGE_SECONDS = 30
SUCCESS_WARNING_RATE_PERCENT = 20


SLA_POLICY_SECONDS = {
    "WAITING": {
        "ok": 30,
        "warning": 60,
    },
    "PROCESSING": {
        "ok": 45,
        "warning": 90,
    },
    "HANDOFF": {
        "ok": 30,
        "warning": 60,
    },
}


def parse_time(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def duration_seconds(start, end):
    return round(
        (
            parse_time(end)
            - parse_time(start)
        ).total_seconds(),
        2,
    )


def classify_transition(from_stage, to_stage):

    if (
        from_stage,
        to_stage,
    ) == (
        "RESPONSIBLE_ASSIGNED",
        "TRANSFERRED_TO_WORK",
    ):
        return "HANDOFF"

    processing_pairs = {
        (
            "DATA_CHECKED",
            "CLARIFICATION",
        ),
        (
            "CLARIFICATION",
            "RESPONSIBLE_ASSIGNED",
        ),
        (
            "TRANSFERRED_TO_WORK",
            "COMPLETED",
        ),
    }

    if (
        from_stage,
        to_stage,
    ) in processing_pairs:
        return "PROCESSING"

    return "WAITING"


def classify_sla(
    transition_type,
    duration,
):

    policy = SLA_POLICY_SECONDS[
        transition_type
    ]

    if duration <= policy["ok"]:
        return "OK"

    if duration <= policy["warning"]:
        return "WARNING"

    return "CRITICAL"


def load_traces():

    if not TRACE_FILE.exists():
        raise SystemExit(
            f"ERROR: trace file not found: {TRACE_FILE}"
        )

    try:
        data = json.loads(
            TRACE_FILE.read_text(
                encoding="utf-8"
            )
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


def build_rows(traces):

    rows = []

    for trace in traces:

        events = trace.get(
            "events",
            [],
        )

        if len(events) < 2:
            continue

        if events[-1].get(
            "stage"
        ) != "COMPLETED":
            continue

        for index in range(
            len(events) - 1
        ):

            current = events[index]
            nxt = events[index + 1]

            try:
                seconds = duration_seconds(
                    current["timestamp"],
                    nxt["timestamp"],
                )
            except Exception:
                continue

            transition_type = (
                classify_transition(
                    current["stage"],
                    nxt["stage"],
                )
            )

            rows.append(
                {
                    "trace_id": trace.get(
                        "trace_id"
                    ),
                    "application_id": trace.get(
                        "application_id"
                    ),
                    "from_stage": current[
                        "stage"
                    ],
                    "to_stage": nxt[
                        "stage"
                    ],
                    "transition_type":
                        transition_type,
                    "duration_seconds":
                        seconds,
                    "sla_status":
                        classify_sla(
                            transition_type,
                            seconds,
                        ),
                }
            )

    return rows


def aggregate(rows):

    groups = defaultdict(list)

    for row in rows:

        key = (
            row["from_stage"],
            row["to_stage"],
            row["transition_type"],
        )

        groups[key].append(row)

    result = []

    for key, items in groups.items():

        durations = [
            item["duration_seconds"]
            for item in items
        ]

        samples = len(durations)

        average = round(
            sum(durations) / samples,
            2,
        )

        warning_or_critical = sum(
            1
            for item in items
            if item["sla_status"]
            in {
                "WARNING",
                "CRITICAL",
            }
        )

        warning_rate = round(
            warning_or_critical
            / samples
            * 100,
            2,
        )

        result.append(
            {
                "from_stage": key[0],
                "to_stage": key[1],
                "transition_type": key[2],
                "samples": samples,
                "average_seconds": average,
                "max_seconds": max(
                    durations
                ),
                "min_seconds": min(
                    durations
                ),
                "warning_rate_percent":
                    warning_rate,
            }
        )

    return sorted(
        result,
        key=lambda item: (
            item["average_seconds"],
            item["max_seconds"],
        ),
        reverse=True,
    )


def find_systemic_candidate(
    groups
):

    candidates = [
        item
        for item in groups
        if item["samples"]
        >= MIN_SYSTEMIC_SAMPLES
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda item: (
            item["warning_rate_percent"],
            item["average_seconds"],
        ),
    )


def build_control_decision(
    candidate
):

    if not candidate:
        return {
            "status": "INSUFFICIENT_SAMPLE",
            "decision": "COLLECT_MORE_DATA",
            "action": (
                "Накопить минимум 3 "
                "завершённых наблюдения."
            ),
        }

    if (
        candidate["average_seconds"]
        <= SUCCESS_AVERAGE_SECONDS
        and candidate[
            "warning_rate_percent"
        ] < SUCCESS_WARNING_RATE_PERCENT
    ):
        return {
            "status": "IMPROVED",
            "decision": "CONTINUE_CONTROL",
            "action": (
                "Метрика находится "
                "в пределах контрольных критериев."
            ),
        }

    if (
        candidate["transition_type"]
        == "HANDOFF"
    ):
        return {
            "status": "NOT_IMPROVED",
            "decision": "IMPROVE_HANDOFF",
            "action": (
                "Проверить механизм передачи "
                "заявки после назначения "
                "ответственного и повторно "
                "измерить следующие заявки."
            ),
        }

    return {
        "status": "NOT_IMPROVED",
        "decision": "INVESTIGATE_PROCESS",
        "action": (
            "Проверить причину превышения SLA "
            "и повторно измерить процесс."
        ),
    }


def main():

    parser = argparse.ArgumentParser(
        description=(
            "A18 Process Control Loop v1.6"
        )
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON",
    )

    args = parser.parse_args()

    traces = load_traces()

    rows = build_rows(
        traces
    )

    groups = aggregate(
        rows
    )

    completed_traces = sum(
        1
        for trace in traces
        if trace.get("events")
        and trace["events"][-1].get(
            "stage"
        ) == "COMPLETED"
    )

    candidate = find_systemic_candidate(
        groups
    )

    decision = build_control_decision(
        candidate
    )

    result = {
        "version": "1.6",
        "completed_traces":
            completed_traces,
        "transition_samples":
            len(rows),
        "systemic_candidate":
            candidate,
        "control": decision,
        "success_criteria": {
            "minimum_samples":
                MIN_SYSTEMIC_SAMPLES,
            "average_seconds_max":
                SUCCESS_AVERAGE_SECONDS,
            "warning_rate_percent_max":
                SUCCESS_WARNING_RATE_PERCENT,
        },
    }

    if args.json:

        print(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=2,
            )
        )

        return

    print(
        "======================================"
    )
    print(
        "A18 PROCESS CONTROL LOOP — v1.6"
    )
    print(
        "======================================"
    )

    print()
    print(
        f"COMPLETED TRACES: "
        f"{completed_traces}"
    )

    print(
        f"TRANSITION SAMPLES: "
        f"{len(rows)}"
    )

    print()
    print(
        "=== CONTROL CRITERIA ==="
    )

    print(
        f"Minimum samples: "
        f"{MIN_SYSTEMIC_SAMPLES}"
    )

    print(
        f"Average target: "
        f"<= {SUCCESS_AVERAGE_SECONDS} sec"
    )

    print(
        f"Warning rate target: "
        f"< {SUCCESS_WARNING_RATE_PERCENT}%"
    )

    print()
    print(
        "=== SYSTEMIC SIGNAL ==="
    )

    if candidate:

        print(
            "STATUS: SYSTEMIC CANDIDATE"
        )

        print(
            f"TRANSITION: "
            f"{candidate['from_stage']} -> "
            f"{candidate['to_stage']}"
        )

        print(
            f"TYPE: "
            f"{candidate['transition_type']}"
        )

        print(
            f"SAMPLES: "
            f"{candidate['samples']}"
        )

        print(
            f"AVERAGE: "
            f"{candidate['average_seconds']} sec"
        )

        print(
            f"MAXIMUM: "
            f"{candidate['max_seconds']} sec"
        )

        print(
            f"WARNING/CRITICAL: "
            f"{candidate['warning_rate_percent']}%"
        )

    else:

        print(
            "STATUS: INSUFFICIENT_SAMPLE"
        )

        print(
            "Системный вывод пока запрещён."
        )

    print()
    print(
        "=== CONTROL DECISION ==="
    )

    print(
        f"STATUS:   "
        f"{decision['status']}"
    )

    print(
        f"DECISION: "
        f"{decision['decision']}"
    )

    print(
        f"ACTION:   "
        f"{decision['action']}"
    )

    print()
    print(
        "=== LOOP ==="
    )

    if decision["status"] == (
        "INSUFFICIENT_SAMPLE"
    ):

        print(
            "TRACE -> COLLECT -> TRACE"
        )

    elif decision["status"] == (
        "NOT_IMPROVED"
    ):

        print(
            "TRACE -> PATTERN -> "
            "DECISION -> ACTION -> "
            "REMEASURE"
        )

    else:

        print(
            "TRACE -> CONTROL -> "
            "CONTINUE"
        )


if __name__ == "__main__":
    main()
