#!/usr/bin/env python3

"""
A18 OS — Process Evidence Gate v1.7

Назначение:
- read-only проверка достаточности доказательной выборки;
- проверка независимости execution traces;
- проверка повторяемости конкретного перехода;
- разрешение / блокировка systemic claim;
- подготовка machine-readable evidence result.

ВАЖНО:
- process_execution_traces.json НЕ изменяется;
- process_management_decisions.jsonl НЕ изменяется;
- SQLite НЕ используется;
- секреты НЕ используются;
- искусственные traces НЕ создаются.
"""

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


BASE_DIR = Path("data/market_validation")

TRACE_FILE = (
    BASE_DIR /
    "process_execution_traces.json"
)


MIN_SYSTEMIC_TRACES = 3
MIN_TRANSITION_SAMPLES = 3
MAX_DUPLICATE_TRACE_RATIO = 0.0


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


def classify_transition(
    from_stage,
    to_stage,
):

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
            f"ERROR: trace file not found: "
            f"{TRACE_FILE}"
        )

    try:
        data = json.loads(
            TRACE_FILE.read_text(
                encoding="utf-8"
            )
        )
    except json.JSONDecodeError:
        raise SystemExit(
            f"ERROR: invalid JSON: "
            f"{TRACE_FILE}"
        )

    if not isinstance(data, list):
        raise SystemExit(
            "ERROR: trace file must contain a list"
        )

    return data


def build_rows(traces):

    rows = []

    for trace in traces:

        trace_id = trace.get(
            "trace_id"
        )

        events = trace.get(
            "events",
            [],
        )

        if not trace_id:
            continue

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
                    "trace_id": trace_id,
                    "application_id":
                        trace.get(
                            "application_id"
                        ),
                    "from_stage":
                        current["stage"],
                    "to_stage":
                        nxt["stage"],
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

        trace_ids = {
            item["trace_id"]
            for item in items
        }

        warning_or_critical = sum(
            1
            for item in items
            if item["sla_status"]
            in {
                "WARNING",
                "CRITICAL",
            }
        )

        samples = len(items)
        independent_traces = len(
            trace_ids
        )

        duplicate_count = (
            samples -
            independent_traces
        )

        duplicate_ratio = round(
            duplicate_count / samples * 100,
            2,
        )

        average = round(
            sum(durations) / samples,
            2,
        )

        result.append(
            {
                "from_stage": key[0],
                "to_stage": key[1],
                "transition_type": key[2],
                "samples": samples,
                "independent_traces":
                    independent_traces,
                "duplicate_samples":
                    duplicate_count,
                "duplicate_trace_ratio_percent":
                    duplicate_ratio,
                "average_seconds":
                    average,
                "max_seconds":
                    max(durations),
                "min_seconds":
                    min(durations),
                "warning_critical_count":
                    warning_or_critical,
                "warning_critical_rate_percent":
                    round(
                        warning_or_critical
                        / samples
                        * 100,
                        2,
                    ),
            }
        )

    return sorted(
        result,
        key=lambda item: (
            item[
                "warning_critical_rate_percent"
            ],
            item["average_seconds"],
            item["independent_traces"],
        ),
        reverse=True,
    )


def evaluate_candidate(candidate):

    if not candidate:

        return {
            "evidence":
                "INSUFFICIENT",
            "systemic_claim":
                "BLOCKED",
            "reason":
                "Нет подходящего перехода "
                "для доказательной проверки.",
            "next_action":
                "COLLECT_REAL_TRACES",
        }

    if (
        candidate["independent_traces"]
        < MIN_SYSTEMIC_TRACES
    ):

        return {
            "evidence":
                "INSUFFICIENT",
            "systemic_claim":
                "BLOCKED",
            "reason": (
                "Недостаточно независимых "
                "завершённых traces."
            ),
            "next_action":
                "COLLECT_REAL_TRACES",
        }

    if (
        candidate["samples"]
        < MIN_TRANSITION_SAMPLES
    ):

        return {
            "evidence":
                "INSUFFICIENT",
            "systemic_claim":
                "BLOCKED",
            "reason": (
                "Недостаточно наблюдений "
                "одного перехода."
            ),
            "next_action":
                "COLLECT_REAL_TRACES",
        }

    if (
        candidate[
            "duplicate_trace_ratio_percent"
        ]
        > MAX_DUPLICATE_TRACE_RATIO
    ):

        return {
            "evidence":
                "INVALID",
            "systemic_claim":
                "BLOCKED",
            "reason": (
                "Выборка содержит "
                "дублирующиеся trace_id."
            ),
            "next_action":
                "REVIEW_TRACE_INDEPENDENCE",
        }

    if (
        candidate[
            "warning_critical_rate_percent"
        ]
        <= 0
    ):

        return {
            "evidence":
                "SUFFICIENT",
            "systemic_claim":
                "NOT_SUPPORTED",
            "reason": (
                "Накоплена независимая "
                "выборка, но повторяющегося "
                "SLA-отклонения не обнаружено."
            ),
            "next_action":
                "CONTINUE_CONTROL",
        }

    return {
        "evidence":
            "SUFFICIENT",
        "systemic_claim":
            "ALLOWED",
        "reason": (
            "Накоплена независимая "
            "выборка с повторяющимся "
            "SLA-отклонением."
        ),
        "next_action":
            "CREATE_SYSTEMIC_SIGNAL",
    }


def main():

    parser = argparse.ArgumentParser(
        description=(
            "A18 Process Evidence Gate v1.7"
        )
    )

    parser.add_argument(
        "--transition",
        default=None,
        help=(
            "Optional transition filter, "
            "example: "
            "RESPONSIBLE_ASSIGNED->"
            "TRANSFERRED_TO_WORK"
        ),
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

    if args.transition:

        filtered = []

        for item in groups:

            transition = (
                f"{item['from_stage']}"
                "->"
                f"{item['to_stage']}"
            )

            if transition == args.transition:
                filtered.append(item)

        groups = filtered

    candidate = (
        groups[0]
        if groups
        else None
    )

    evidence = evaluate_candidate(
        candidate
    )

    completed_traces = sum(
        1
        for trace in traces
        if trace.get("events")
        and trace["events"][-1].get(
            "stage"
        ) == "COMPLETED"
    )

    result = {
        "version": "1.7",
        "completed_traces":
            completed_traces,
        "transition_samples":
            len(rows),
        "candidate":
            candidate,
        "evidence":
            evidence,
        "criteria": {
            "minimum_systemic_traces":
                MIN_SYSTEMIC_TRACES,
            "minimum_transition_samples":
                MIN_TRANSITION_SAMPLES,
            "max_duplicate_trace_ratio_percent":
                MAX_DUPLICATE_TRACE_RATIO,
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
        "A18 PROCESS EVIDENCE GATE — v1.7"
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
        "=== EVIDENCE CRITERIA ==="
    )

    print(
        f"Minimum independent traces: "
        f"{MIN_SYSTEMIC_TRACES}"
    )

    print(
        f"Minimum transition samples: "
        f"{MIN_TRANSITION_SAMPLES}"
    )

    print(
        f"Maximum duplicate ratio: "
        f"{MAX_DUPLICATE_TRACE_RATIO}%"
    )

    print()
    print(
        "=== CANDIDATE ==="
    )

    if candidate:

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
            f"INDEPENDENT TRACES: "
            f"{candidate['independent_traces']}"
        )

        print(
            f"DUPLICATE RATIO: "
            f"{candidate['duplicate_trace_ratio_percent']}%"
        )

        print(
            f"AVERAGE: "
            f"{candidate['average_seconds']} sec"
        )

        print(
            f"WARNING/CRITICAL: "
            f"{candidate['warning_critical_rate_percent']}%"
        )

    else:

        print(
            "No candidate available."
        )

    print()
    print(
        "=== EVIDENCE GATE ==="
    )

    print(
        f"EVIDENCE: "
        f"{evidence['evidence']}"
    )

    print(
        f"SYSTEMIC CLAIM: "
        f"{evidence['systemic_claim']}"
    )

    print(
        f"REASON: "
        f"{evidence['reason']}"
    )

    print(
        f"NEXT ACTION: "
        f"{evidence['next_action']}"
    )

    print()
    print(
        "=== GOVERNANCE ==="
    )

    if (
        evidence["systemic_claim"]
        == "ALLOWED"
    ):

        print(
            "SYSTEMIC SIGNAL MAY BE CREATED."
        )

    else:

        print(
            "SYSTEMIC SIGNAL CREATION BLOCKED."
        )

    print()
    print(
        "=== DATA SAFETY ==="
    )

    print(
        "TRACE FILE: READ-ONLY"
    )

    print(
        "DECISION LEDGER: NOT MODIFIED"
    )

    print(
        "SQLITE: NOT USED"
    )

    print(
        "SECRETS: NOT USED"
    )


if __name__ == "__main__":
    main()
