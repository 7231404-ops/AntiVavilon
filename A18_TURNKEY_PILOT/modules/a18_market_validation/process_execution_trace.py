#!/usr/bin/env python3
"""
A18 OS — Process Execution Trace v1.0

Назначение:
- наблюдение реального прохождения заявки;
- фиксация этапов процесса;
- расчёт длительности этапов;
- выявление фактического узкого места.

Хранилище:
data/market_validation/process_execution_traces.json

Не изменяет process_audits.json.
Не использует SQLite.
Не содержит секретов.
"""

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path("data/market_validation")
TRACE_FILE = BASE_DIR / "process_execution_traces.json"

STAGES = [
    "RECEIVED",
    "RECORDED",
    "DATA_CHECKED",
    "CLARIFICATION",
    "RESPONSIBLE_ASSIGNED",
    "TRANSFERRED_TO_WORK",
    "COMPLETED",
]


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_traces():
    if not TRACE_FILE.exists():
        return []

    try:
        data = json.loads(TRACE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise SystemExit(f"ERROR: invalid JSON: {TRACE_FILE}")

    if not isinstance(data, list):
        raise SystemExit("ERROR: process_execution_traces.json must contain a list")

    return data


def save_traces(traces):
    BASE_DIR.mkdir(parents=True, exist_ok=True)

    tmp = TRACE_FILE.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(traces, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp.replace(TRACE_FILE)


def find_trace(traces, trace_id):
    for trace in traces:
        if trace.get("trace_id") == trace_id:
            return trace
    return None


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def duration_seconds(start, end):
    return round(
        (parse_time(end) - parse_time(start)).total_seconds(),
        2,
    )


def duration_minutes(start, end):
    return round(
        duration_seconds(start, end) / 60,
        2,
    )


def cmd_new(args):
    traces = load_traces()

    trace_id = f"trace_{uuid.uuid4().hex[:12]}"

    trace = {
        "trace_id": trace_id,
        "audit_id": args.audit_id,
        "company": args.company,
        "process_name": args.process,
        "application_id": args.application_id,
        "status": "OBSERVING",
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "events": [],
    }

    traces.append(trace)
    save_traces(traces)

    print("======================================")
    print("A18 PROCESS EXECUTION TRACE — NEW")
    print("======================================")
    print(f"Trace ID:       {trace_id}")
    print(f"Audit ID:       {args.audit_id}")
    print(f"Company:        {args.company}")
    print(f"Process:        {args.process}")
    print(f"Application:    {args.application_id}")
    print("Status:         OBSERVING")
    print()
    print("Следующий шаг:")
    print(
        f"python3 modules/a18_market_validation/process_execution_trace.py "
        f"event --trace {trace_id} --stage RECEIVED"
    )


def cmd_event(args):
    traces = load_traces()
    trace = find_trace(traces, args.trace)

    if not trace:
        raise SystemExit(f"ERROR: trace not found: {args.trace}")

    if args.stage not in STAGES:
        raise SystemExit(
            f"ERROR: unknown stage {args.stage}. "
            f"Allowed: {', '.join(STAGES)}"
        )

    timestamp = args.time or now_iso()

    event = {
        "event_id": f"event_{uuid.uuid4().hex[:12]}",
        "stage": args.stage,
        "timestamp": timestamp,
        "responsible": args.responsible or None,
        "note": args.note or None,
    }

    trace["events"].append(event)

    if args.stage == "COMPLETED":
        trace["status"] = "COMPLETED"
    else:
        trace["status"] = "OBSERVING"

    trace["updated_at"] = now_iso()

    save_traces(traces)

    print("======================================")
    print("A18 PROCESS TRACE — EVENT RECORDED")
    print("======================================")
    print(f"Trace:       {trace['trace_id']}")
    print(f"Stage:       {args.stage}")
    print(f"Timestamp:   {timestamp}")

    if args.responsible:
        print(f"Responsible: {args.responsible}")

    if args.note:
        print(f"Note:        {args.note}")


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


def classify_sla(transition_type, duration_seconds_value):
    """
    SLA classification.

    OK        <= ok threshold
    WARNING   > ok and <= warning
    CRITICAL  > warning
    """
    policy = SLA_POLICY_SECONDS.get(
        transition_type,
        SLA_POLICY_SECONDS["WAITING"],
    )

    if duration_seconds_value <= policy["ok"]:
        return "OK"

    if duration_seconds_value <= policy["warning"]:
        return "WARNING"

    return "CRITICAL"


def build_management_decision(
    transition_type,
    sla_status,
    from_stage,
    to_stage,
    duration_seconds_value,
):
    if sla_status == "OK":
        return {
            "status": "NO_ACTION",
            "decision": "CONTINUE",
            "reason": "Переход выполнен в пределах SLA.",
        }

    if transition_type == "HANDOFF":
        if sla_status == "CRITICAL":
            return {
                "status": "CRITICAL",
                "decision": "ESCALATE_HANDOFF",
                "reason": (
                    "Критическая задержка передачи заявки "
                    "после назначения ответственного."
                ),
            }

        return {
            "status": "WARNING",
            "decision": "IMPROVE_HANDOFF",
            "reason": (
                "Передача заявки ответственному сотруднику "
                "превышает целевой SLA."
            ),
        }

    if sla_status == "CRITICAL":
        return {
            "status": "CRITICAL",
            "decision": "INVESTIGATE_PROCESS",
            "reason": (
                "Критическое превышение SLA "
                "на этапе процесса."
            ),
        }

    return {
        "status": "WARNING",
        "decision": "MONITOR_PROCESS",
        "reason": (
            "Этап превышает целевой SLA. "
            "Требуется наблюдение."
        ),
    }


def classify_transition(from_stage, to_stage):
    """
    Классификация перехода для управленческого анализа.

    HANDOFF    — передача ответственности / заявки
    WAITING    — ожидание следующего действия
    PROCESSING — фактическая обработка
    """

    handoff_pairs = {
        ("RESPONSIBLE_ASSIGNED", "TRANSFERRED_TO_WORK"),
    }

    processing_pairs = {
        ("TRANSFERRED_TO_WORK", "COMPLETED"),
        ("DATA_CHECKED", "CLARIFICATION"),
        ("CLARIFICATION", "RESPONSIBLE_ASSIGNED"),
    }

    if (from_stage, to_stage) in handoff_pairs:
        return "HANDOFF"

    if (from_stage, to_stage) in processing_pairs:
        return "PROCESSING"

    return "WAITING"


def derive_status(trace):
    """
    Статус определяется по фактическому последнему событию,
    а не только по сохранённому полю status.
    """

    events = trace.get("events", [])

    if not events:
        return trace.get("status", "OBSERVING")

    if events[-1].get("stage") == "COMPLETED":
        return "COMPLETED"

    return "OBSERVING"


def build_analysis(trace):
    events = trace.get("events", [])

    analysis = []

    for i in range(len(events) - 1):
        current = events[i]
        nxt = events[i + 1]

        try:
            minutes = duration_minutes(
                current["timestamp"],
                nxt["timestamp"],
            )
        except Exception:
            continue

        seconds = duration_seconds(
            current["timestamp"],
            nxt["timestamp"],
        )

        transition_type = classify_transition(
            current["stage"],
            nxt["stage"],
        )

        sla_status = classify_sla(
            transition_type,
            seconds,
        )

        management = build_management_decision(
            transition_type,
            sla_status,
            current["stage"],
            nxt["stage"],
            seconds,
        )

        analysis.append(
            {
                "from_stage": current["stage"],
                "to_stage": nxt["stage"],
                "transition_type": transition_type,
                "duration_seconds": seconds,
                "duration_minutes": round(seconds / 60, 2),
                "sla_status": sla_status,
                "sla_policy_seconds": SLA_POLICY_SECONDS[
                    transition_type
                ],
                "management": management,
            }
        )

    bottleneck = None

    if analysis:
        bottleneck = max(
            analysis,
            key=lambda item: item["duration_minutes"],
        )

    return analysis, bottleneck


def cmd_report(args):
    traces = load_traces()
    trace = find_trace(traces, args.trace)

    if not trace:
        raise SystemExit(f"ERROR: trace not found: {args.trace}")

    analysis, bottleneck = build_analysis(trace)

    print("======================================")
    print("A18 PROCESS EXECUTION TRACE — REPORT")
    print("======================================")

    print(f"Trace ID:      {trace['trace_id']}")
    print(f"Audit ID:      {trace['audit_id']}")
    print(f"Company:       {trace['company']}")
    print(f"Process:       {trace['process_name']}")
    print(f"Application:   {trace['application_id']}")
    effective_status = derive_status(trace)

    print(f"Stored status:  {trace.get('status')}")
    print(f"Effective status: {effective_status}")

    print()
    print("=== EVENTS ===")

    for event in trace["events"]:
        print(
            event["timestamp"],
            "|",
            event["stage"],
            "|",
            event.get("responsible") or "-",
            "|",
            event.get("note") or "",
        )

    print()
    print("=== STAGE DURATIONS ===")

    if not analysis:
        print("Недостаточно событий для расчёта.")
    else:
        for item in analysis:
            policy = item["sla_policy_seconds"]

            print(
                f"{item['from_stage']} -> "
                f"{item['to_stage']}: "
                f"{item['duration_seconds']} sec "
                f"({item['duration_minutes']} min) "
                f"[{item['transition_type']}] "
                f"SLA={item['sla_status']} "
                f"(OK<={policy['ok']}s, "
                f"WARNING<={policy['warning']}s)"
            )

    print()
    print("=== TOTAL TRACE TIME ===")

    if len(trace["events"]) >= 2:
        total_seconds = duration_seconds(
            trace["events"][0]["timestamp"],
            trace["events"][-1]["timestamp"],
        )
        print(
            f"{total_seconds} sec "
            f"({round(total_seconds / 60, 2)} min)"
        )
    else:
        print("Недостаточно событий для расчёта.")

    print()
    print("=== SLA ANALYSIS ===")

    if not analysis:
        print("Недостаточно событий для SLA-анализа.")
    else:
        for item in analysis:
            management = item["management"]

            print(
                f"{item['from_stage']} -> "
                f"{item['to_stage']}: "
                f"{item['sla_status']} | "
                f"{management['decision']} | "
                f"{management['reason']}"
            )

    print()
    print("=== MANAGEMENT DECISION ===")

    if not analysis:
        print("Недостаточно данных для управленческого решения.")
    else:
        critical = [
            item for item in analysis
            if item["sla_status"] == "CRITICAL"
        ]

        warning = [
            item for item in analysis
            if item["sla_status"] == "WARNING"
        ]

        if critical:
            item = max(
                critical,
                key=lambda x: x["duration_seconds"],
            )

            management = item["management"]

            print("STATUS:      CRITICAL")
            print(f"DECISION:    {management['decision']}")
            print(
                f"TRANSITION:  "
                f"{item['from_stage']} -> {item['to_stage']}"
            )
            print(
                f"DURATION:    "
                f"{item['duration_seconds']} sec"
            )
            print(
                f"REASON:      "
                f"{management['reason']}"
            )

        elif warning:
            item = max(
                warning,
                key=lambda x: x["duration_seconds"],
            )

            management = item["management"]

            print("STATUS:      WARNING")
            print(f"DECISION:    {management['decision']}")
            print(
                f"TRANSITION:  "
                f"{item['from_stage']} -> {item['to_stage']}"
            )
            print(
                f"DURATION:    "
                f"{item['duration_seconds']} sec"
            )
            print(
                f"REASON:      "
                f"{management['reason']}"
            )

        else:
            print("STATUS:      OK")
            print("DECISION:    CONTINUE")
            print(
                "Все измеренные переходы находятся "
                "в пределах SLA."
            )

    print()
    print("=== BOTTLENECK ===")

    if bottleneck:
        print(
            f"{bottleneck['from_stage']} -> "
            f"{bottleneck['to_stage']}"
        )
        print(
            f"Duration: "
            f"{bottleneck['duration_seconds']} sec "
            f"({bottleneck['duration_minutes']} min)"
        )
        print(
            f"Type:     "
            f"{bottleneck['transition_type']}"
        )
        print(
            f"SLA:      "
            f"{bottleneck['sla_status']}"
        )
        print(
            f"Decision: "
            f"{bottleneck['management']['decision']}"
        )
    else:
        print("Пока не определён.")

    print()
    print("=== MANAGEMENT SIGNAL ===")

    if bottleneck:
        if bottleneck["transition_type"] == "HANDOFF":
            print(
                "Обнаружена задержка передачи заявки "
                "после назначения ответственного."
            )
        else:
            print(
                "Фактически самое длительное ожидание обнаружено "
                "между указанными этапами."
            )
    else:
        print(
            "Недостаточно фактических данных. "
            "Продолжить наблюдение."
        )


def cmd_list(args):
    traces = load_traces()

    print("======================================")
    print("A18 PROCESS EXECUTION TRACE — LIST")
    print("======================================")

    if not traces:
        print("NO TRACES")
        return

    for trace in traces:
        print(
            trace["trace_id"],
            "|",
            f"audit={trace['audit_id']}",
            "|",
            trace["company"],
            "|",
            trace["process_name"],
            "|",
            trace["application_id"],
            "|",
            trace["status"],
            "| events=",
            len(trace.get("events", [])),
        )


def main():
    parser = argparse.ArgumentParser(
        description="A18 Process Execution Trace"
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new")
    p_new.add_argument("--audit-id", required=True, type=int)
    p_new.add_argument("--company", required=True)
    p_new.add_argument("--process", required=True)
    p_new.add_argument("--application-id", required=True)
    p_new.set_defaults(func=cmd_new)

    p_event = sub.add_parser("event")
    p_event.add_argument("--trace", required=True)
    p_event.add_argument("--stage", required=True)
    p_event.add_argument("--responsible")
    p_event.add_argument("--note")
    p_event.add_argument(
        "--time",
        help="ISO timestamp; if omitted, current UTC time is used",
    )
    p_event.set_defaults(func=cmd_event)

    p_report = sub.add_parser("report")
    p_report.add_argument("--trace", required=True)
    p_report.set_defaults(func=cmd_report)

    p_list = sub.add_parser("list")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
