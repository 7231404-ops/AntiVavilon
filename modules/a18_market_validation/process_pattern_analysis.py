#!/usr/bin/env python3

"""
A18 OS — Process Pattern Analysis v1.5

Назначение:
- read-only анализ нескольких execution traces;
- поиск повторяющихся узких мест;
- расчёт среднего / максимального времени перехода;
- определение системного SLA-сигнала;
- рекомендации для управленческого решения.

ВАЖНО:
- process_execution_traces.json НЕ изменяется;
- process_management_decisions.jsonl НЕ изменяется;
- SQLite НЕ используется;
- секреты НЕ используются.
"""

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path("data/market_validation")
TRACE_FILE = BASE_DIR / "process_execution_traces.json"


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
            parse_time(end) -
            parse_time(start)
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


def build_transition_rows(traces):

    rows = []

    for trace in traces:

        events = trace.get(
            "events",
            [],
        )

        if len(events) < 2:
            continue

        if events[-1].get("stage") != "COMPLETED":
            continue

        for i in range(
            len(events) - 1
        ):

            current = events[i]
            nxt = events[i + 1]

            try:
                seconds = duration_seconds(
                    current["timestamp"],
                    nxt["timestamp"],
                )
            except Exception:
                continue

            transition_type = classify_transition(
                current["stage"],
                nxt["stage"],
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

        count = len(durations)

        average = round(
            sum(durations) / count,
            2,
        )

        warning_count = sum(
            1
            for item in items
            if item["sla_status"]
            == "WARNING"
        )

        critical_count = sum(
            1
            for item in items
            if item["sla_status"]
            == "CRITICAL"
        )

        ok_count = sum(
            1
            for item in items
            if item["sla_status"]
            == "OK"
        )

        result.append(
            {
                "from_stage": key[0],
                "to_stage": key[1],
                "transition_type": key[2],
                "samples": count,
                "average_seconds": average,
                "max_seconds": max(durations),
                "min_seconds": min(durations),
                "ok_count": ok_count,
                "warning_count": warning_count,
                "critical_count": critical_count,
                "warning_rate_percent": round(
                    (
                        warning_count +
                        critical_count
                    )
                    / count
                    * 100,
                    2,
                ),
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


def main():

    parser = argparse.ArgumentParser(
        description=(
            "A18 Process Pattern Analysis v1.5"
        )
    )

    args = parser.parse_args()

    traces = load_traces()

    rows = build_transition_rows(
        traces
    )

    groups = aggregate(rows)

    completed_traces = sum(
        1
        for trace in traces
        if trace.get("events")
        and trace["events"][-1].get(
            "stage"
        ) == "COMPLETED"
    )

    print(
        "======================================"
    )
    print(
        "A18 PROCESS PATTERN ANALYSIS — v1.5"
    )
    print(
        "======================================"
    )

    print()
    print(
        f"TOTAL TRACES:      {len(traces)}"
    )

    print(
        f"COMPLETED TRACES:  {completed_traces}"
    )

    print(
        f"TRANSITION SAMPLES:{len(rows)}"
    )

    print()
    print(
        "=== TRANSITION PATTERNS ==="
    )

    if not groups:
        print(
            "Недостаточно завершённых traces."
        )
        return

    for item in groups:

        print()

        print(
            f"{item['from_stage']} -> "
            f"{item['to_stage']}"
        )

        print(
            f"Type:       "
            f"{item['transition_type']}"
        )

        print(
            f"Samples:    "
            f"{item['samples']}"
        )

        print(
            f"Average:    "
            f"{item['average_seconds']} sec"
        )

        print(
            f"Maximum:    "
            f"{item['max_seconds']} sec"
        )

        print(
            f"Minimum:    "
            f"{item['min_seconds']} sec"
        )

        print(
            f"WARNING/CRITICAL: "
            f"{item['warning_rate_percent']}%"
        )

    print()
    print(
        "=== SYSTEMIC BOTTLENECK CANDIDATE ==="
    )

    candidate = groups[0]

    if candidate["samples"] >= 3:
        print(
            "STATUS: SYSTEMIC CANDIDATE"
        )
        print(
            f"TRANSITION: "
            f"{candidate['from_stage']} -> "
            f"{candidate['to_stage']}"
        )
        print(
            f"AVERAGE: "
            f"{candidate['average_seconds']} sec"
        )
        print(
            f"SAMPLES: "
            f"{candidate['samples']}"
        )

        if (
            candidate[
                "warning_rate_percent"
            ] >= 50
        ):
            print(
                "SIGNAL: Повторяющееся превышение SLA."
            )
        else:
            print(
                "SIGNAL: Требуется продолжение наблюдения."
            )

    else:

        print(
            "STATUS: INSUFFICIENT_SAMPLE"
        )

        print(
            "Нужно минимум 3 завершённых "
            "наблюдения для вывода о системности."
        )

    print()
    print(
        "=== MANAGEMENT INTERPRETATION ==="
    )

    if candidate["samples"] >= 3:

        if (
            candidate[
                "warning_rate_percent"
            ] >= 50
        ):

            print(
                "Рекомендация: улучшить механизм "
                "передачи заявки и повторно проверить "
                "метрику после изменения."
            )

        else:

            print(
                "Рекомендация: продолжить наблюдение "
                "до накопления устойчивого сигнала."
            )

    else:

        print(
            "Текущий результат нельзя считать "
            "доказательством системной проблемы."
        )


if __name__ == "__main__":
    main()
