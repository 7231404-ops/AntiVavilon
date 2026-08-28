#!/usr/bin/env python3
"""
A18 OS — Process Management Decision v1.4

Назначение:
- read-only анализ execution trace;
- определение primary bottleneck;
- SLA-based management decision;
- формирование next action;
- запись управленческого сигнала в отдельный JSONL ledger.

ВАЖНО:
- process_execution_traces.json НЕ изменяется;
- исторические события НЕ изменяются;
- SQLite НЕ используется;
- секреты НЕ используются.
"""

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path("data/market_validation")

TRACE_FILE = (
    BASE_DIR /
    "process_execution_traces.json"
)

DECISION_LEDGER = (
    BASE_DIR /
    "process_management_decisions.jsonl"
)


def now_iso():
    return datetime.now(timezone.utc).isoformat()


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


def find_trace(traces, trace_id):
    for trace in traces:
        if trace.get("trace_id") == trace_id:
            return trace

    return None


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
    handoff_pairs = {
        (
            "RESPONSIBLE_ASSIGNED",
            "TRANSFERRED_TO_WORK",
        ),
    }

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
    ) in handoff_pairs:
        return "HANDOFF"

    if (
        from_stage,
        to_stage,
    ) in processing_pairs:
        return "PROCESSING"

    return "WAITING"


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


def classify_sla(
    transition_type,
    duration,
):
    policy = SLA_POLICY_SECONDS.get(
        transition_type,
        SLA_POLICY_SECONDS["WAITING"],
    )

    if duration <= policy["ok"]:
        return "OK"

    if duration <= policy["warning"]:
        return "WARNING"

    return "CRITICAL"


def build_analysis(trace):
    events = trace.get("events", [])

    analysis = []

    for i in range(len(events) - 1):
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

        sla_status = classify_sla(
            transition_type,
            seconds,
        )

        policy = SLA_POLICY_SECONDS[
            transition_type
        ]

        excess_seconds = round(
            max(
                0,
                seconds - policy["ok"],
            ),
            2,
        )

        excess_percent = 0

        if policy["ok"] > 0:
            excess_percent = round(
                (
                    excess_seconds /
                    policy["ok"]
                ) * 100,
                2,
            )

        analysis.append(
            {
                "from_stage": current["stage"],
                "to_stage": nxt["stage"],
                "transition_type": transition_type,
                "duration_seconds": seconds,
                "duration_minutes": round(
                    seconds / 60,
                    2,
                ),
                "sla_status": sla_status,
                "sla_target_seconds": policy["ok"],
                "sla_warning_seconds": policy["warning"],
                "excess_seconds": excess_seconds,
                "excess_percent": excess_percent,
            }
        )

    return analysis


def derive_effective_status(trace):
    events = trace.get("events", [])

    if not events:
        return trace.get(
            "status",
            "OBSERVING",
        )

    if events[-1].get("stage") == "COMPLETED":
        return "COMPLETED"

    return "OBSERVING"


def choose_bottleneck(analysis):
    if not analysis:
        return None

    return max(
        analysis,
        key=lambda item: item[
            "duration_seconds"
        ],
    )


def choose_primary_signal(analysis):
    if not analysis:
        return None

    critical = [
        item for item in analysis
        if item["sla_status"] == "CRITICAL"
    ]

    if critical:
        return max(
            critical,
            key=lambda item: item[
                "excess_seconds"
            ],
        )

    warning = [
        item for item in analysis
        if item["sla_status"] == "WARNING"
    ]

    if warning:
        return max(
            warning,
            key=lambda item: item[
                "excess_seconds"
            ],
        )

    return None


def build_decision(
    primary_signal,
):
    if not primary_signal:
        return {
            "status": "OK",
            "decision": "CONTINUE",
            "next_action": (
                "Продолжить текущий процесс "
                "и наблюдение."
            ),
        }

    transition_type = (
        primary_signal["transition_type"]
    )

    sla_status = (
        primary_signal["sla_status"]
    )

    if transition_type == "HANDOFF":
        if sla_status == "CRITICAL":
            return {
                "status": "CRITICAL",
                "decision": "ESCALATE_HANDOFF",
                "next_action": (
                    "Немедленно проверить механизм "
                    "передачи заявки после назначения "
                    "ответственного."
                ),
            }

        return {
            "status": "WARNING",
            "decision": "IMPROVE_HANDOFF",
            "next_action": (
                "Сократить время передачи заявки "
                "после назначения ответственного "
                "и повторно измерить процесс."
            ),
        }

    if sla_status == "CRITICAL":
        return {
            "status": "CRITICAL",
            "decision": "INVESTIGATE_PROCESS",
            "next_action": (
                "Провести проверку причины "
                "критического превышения SLA."
            ),
        }

    return {
        "status": "WARNING",
        "decision": "MONITOR_PROCESS",
        "next_action": (
            "Наблюдать этап и повторно измерить "
            "процесс на следующей заявке."
        ),
    }


def build_decision_record(trace):
    analysis = build_analysis(trace)

    bottleneck = choose_bottleneck(
        analysis
    )

    primary_signal = choose_primary_signal(
        analysis
    )

    decision = build_decision(
        primary_signal
    )

    total_seconds = None

    events = trace.get("events", [])

    if len(events) >= 2:
        try:
            total_seconds = duration_seconds(
                events[0]["timestamp"],
                events[-1]["timestamp"],
            )
        except Exception:
            total_seconds = None

    record = {
        "decision_id": (
            f"decision_{uuid.uuid4().hex[:12]}"
        ),
        "timestamp": now_iso(),
        "trace_id": trace["trace_id"],
        "audit_id": trace.get("audit_id"),
        "company": trace.get("company"),
        "process_name": trace.get(
            "process_name"
        ),
        "application_id": trace.get(
            "application_id"
        ),
        "process_status": (
            derive_effective_status(trace)
        ),
        "total_trace_seconds": total_seconds,
        "total_trace_minutes": (
            round(total_seconds / 60, 2)
            if total_seconds is not None
            else None
        ),
        "primary_bottleneck": (
            bottleneck
        ),
        "primary_signal": (
            primary_signal
        ),
        "management": decision,
    }

    return record


def append_decision(record):
    BASE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with DECISION_LEDGER.open(
        "a",
        encoding="utf-8",
    ) as f:
        f.write(
            json.dumps(
                record,
                ensure_ascii=False,
            )
            + "\n"
        )


def cmd_decide(args):
    traces = load_traces()

    trace = find_trace(
        traces,
        args.trace,
    )

    if not trace:
        raise SystemExit(
            f"ERROR: trace not found: "
            f"{args.trace}"
        )

    record = build_decision_record(
        trace
    )

    if args.commit:
        append_decision(record)

    print(
        "======================================"
    )
    print(
        "A18 PROCESS DECISION — v1.4"
    )
    print(
        "======================================"
    )

    print(
        f"Decision ID:  "
        f"{record['decision_id']}"
    )
    print(
        f"Trace ID:     "
        f"{record['trace_id']}"
    )
    print(
        f"Process:      "
        f"{record['process_name']}"
    )
    print(
        f"Application:  "
        f"{record['application_id']}"
    )
    print(
        f"Status:       "
        f"{record['process_status']}"
    )

    print()
    print(
        "=== PRIMARY BOTTLENECK ==="
    )

    bottleneck = record[
        "primary_bottleneck"
    ]

    if bottleneck:
        print(
            f"{bottleneck['from_stage']} "
            f"-> "
            f"{bottleneck['to_stage']}"
        )
        print(
            f"Duration: "
            f"{bottleneck['duration_seconds']} sec"
        )
        print(
            f"Type:     "
            f"{bottleneck['transition_type']}"
        )
        print(
            f"SLA:      "
            f"{bottleneck['sla_status']}"
        )

    else:
        print(
            "Bottleneck not detected."
        )

    print()
    print(
        "=== PRIMARY SIGNAL ==="
    )

    signal = record[
        "primary_signal"
    ]

    if signal:
        print(
            f"Transition: "
            f"{signal['from_stage']} "
            f"-> "
            f"{signal['to_stage']}"
        )
        print(
            f"SLA:        "
            f"{signal['sla_status']}"
        )
        print(
            f"Target:     "
            f"{signal['sla_target_seconds']} sec"
        )
        print(
            f"Actual:     "
            f"{signal['duration_seconds']} sec"
        )
        print(
            f"Excess:     "
            f"{signal['excess_seconds']} sec "
            f"(+{signal['excess_percent']}%)"
        )
    else:
        print(
            "No SLA deviation."
        )

    print()
    print(
        "=== MANAGEMENT DECISION ==="
    )

    management = record[
        "management"
    ]

    print(
        f"STATUS:      "
        f"{management['status']}"
    )
    print(
        f"DECISION:    "
        f"{management['decision']}"
    )
    print(
        f"NEXT ACTION: "
        f"{management['next_action']}"
    )

    print()
    print(
        "=== TOTAL TRACE ==="
    )

    print(
        f"{record['total_trace_seconds']} sec "
        f"({record['total_trace_minutes']} min)"
    )

    print()
    print(
        "=== LEDGER ==="
    )

    if args.commit:
        print(
            f"RECORDED: {DECISION_LEDGER}"
        )
    else:
        print(
            "DRY-RUN: decision not recorded."
        )


def cmd_list(args):
    if not DECISION_LEDGER.exists():
        print(
            "No management decisions recorded."
        )
        return

    print(
        "======================================"
    )
    print(
        "A18 PROCESS DECISION — LEDGER"
    )
    print(
        "======================================"
    )

    count = 0

    for line in DECISION_LEDGER.read_text(
        encoding="utf-8"
    ).splitlines():

        try:
            record = json.loads(line)
        except Exception:
            continue

        count += 1

        management = record.get(
            "management",
            {},
        )

        signal = record.get(
            "primary_signal"
        )

        print()
        print(
            f"{record.get('timestamp')} | "
            f"{record.get('trace_id')} | "
            f"{management.get('status')} | "
            f"{management.get('decision')}"
        )

        if signal:
            print(
                f"  {signal.get('from_stage')} "
                f"-> "
                f"{signal.get('to_stage')} | "
                f"{signal.get('duration_seconds')} sec | "
                f"SLA={signal.get('sla_status')}"
            )

    print()
    print(
        f"DECISIONS: {count}"
    )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "A18 Process Management Decision v1.4"
        )
    )

    sub = parser.add_subparsers(
        dest="command",
        required=True,
    )

    decide = sub.add_parser(
        "decide"
    )

    decide.add_argument(
        "--trace",
        required=True,
    )

    decide.add_argument(
        "--commit",
        action="store_true",
        help=(
            "Record decision in management ledger"
        ),
    )

    decide.set_defaults(
        func=cmd_decide
    )

    listing = sub.add_parser(
        "list"
    )

    listing.set_defaults(
        func=cmd_list
    )

    args = parser.parse_args()

    args.func(args)


if __name__ == "__main__":
    main()
