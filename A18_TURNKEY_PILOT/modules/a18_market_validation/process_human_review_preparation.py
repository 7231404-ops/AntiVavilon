#!/usr/bin/env python3

"""
A18 OS — Human Review Preparation Gate v1.9.3.2

Назначение:
- подготовка объективного пакета для следующего human review;
- использование только реальных execution traces;
- проверка текущего Evidence Gate;
- фиксация NEED_MORE_EVIDENCE до достижения порога;
- подготовка reviewer packet без права автоматического APPROVE;
- production/Telegram activation НЕ выполняется.

ВАЖНО:
- synthetic traces НЕ создаются;
- process_execution_traces.json НЕ изменяется;
- process_management_decisions.jsonl НЕ изменяется;
- process_human_reviews.jsonl НЕ изменяется;
- approved dataset НЕ создаётся;
- production/Telegram НЕ активируются.
"""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path("data/market_validation")

TRACE_FILE = BASE_DIR / "process_execution_traces.json"
REVIEW_LEDGER = BASE_DIR / "process_human_reviews.jsonl"
OUTPUT_FILE = BASE_DIR / "human_review_preparation.json"

MIN_SYSTEMIC_TRACES = 3
MIN_TRANSITION_SAMPLES = 3
MAX_DUPLICATE_TRACE_RATIO = 0.0


REVIEWER = "Давыдова Ирина Владимировна"
ROLE = "инженер отдела эксплуатации ТЧЭ-20"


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


def completed_trace_ids(traces):
    result = []

    for trace in traces:
        events = trace.get("events", [])

        if (
            trace.get("trace_id")
            and events
            and events[-1].get("stage") == "COMPLETED"
        ):
            result.append(trace["trace_id"])

    return result


def load_existing_reviews():
    if not REVIEW_LEDGER.exists():
        return []

    reviews = []

    for line in REVIEW_LEDGER.read_text(
        encoding="utf-8"
    ).splitlines():

        try:
            record = json.loads(line)
        except Exception:
            continue

        reviews.append(record)

    return reviews


def build_preparation():
    traces = load_traces()

    completed_ids = completed_trace_ids(traces)
    reviews = load_existing_reviews()

    completed_count = len(completed_ids)

    evidence_status = (
        "REVIEWABLE"
        if completed_count >= MIN_SYSTEMIC_TRACES
        else "NEED_MORE_EVIDENCE"
    )

    latest_review = (
        reviews[-1]
        if reviews
        else None
    )

    packet = {
        "version": "1.9.3.2",
        "timestamp": now_iso(),

        "reviewer": {
            "name": REVIEWER,
            "role": ROLE,
        },

        "evidence": {
            "completed_traces": completed_count,
            "required_completed_traces":
                MIN_SYSTEMIC_TRACES,
            "remaining_traces": max(
                0,
                MIN_SYSTEMIC_TRACES - completed_count,
            ),
            "status": evidence_status,
            "trace_ids": completed_ids,
        },

        "transition_requirement": {
            "minimum_samples":
                MIN_TRANSITION_SAMPLES,
            "maximum_duplicate_ratio_percent":
                MAX_DUPLICATE_TRACE_RATIO,
        },

        "previous_review": {
            "exists": latest_review is not None,
            "final_decision":
                (
                    latest_review.get("final_decision")
                    if latest_review
                    else None
                ),
            "governance":
                (
                    latest_review.get("governance")
                    if latest_review
                    else None
                ),
        },

        "governance": {
            "approval_allowed":
                evidence_status == "REVIEWABLE",

            "automatic_approval":
                False,

            "synthetic_traces":
                False,

            "production_activation":
                False,

            "telegram_activation":
                False,

            "approved_dataset_created":
                False,
        },

        "next_action": (
            "COLLECT_REAL_TRACES"
            if evidence_status == "NEED_MORE_EVIDENCE"
            else "REQUEST_HUMAN_REVIEW"
        ),
    }

    return packet


def main():
    parser = argparse.ArgumentParser(
        description=(
            "A18 Human Review Preparation "
            "Gate v1.9.3.2"
        )
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON",
    )

    parser.add_argument(
        "--write",
        action="store_true",
        help="Write preparation packet",
    )

    args = parser.parse_args()

    packet = build_preparation()

    if args.write:
        BASE_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        OUTPUT_FILE.write_text(
            json.dumps(
                packet,
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    if args.json:
        print(
            json.dumps(
                packet,
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    print("======================================")
    print(
        "A18 HUMAN REVIEW PREPARATION — v1.9.3.2"
    )
    print("======================================")

    print()
    print("=== REVIEWER ===")
    print(f"NAME: {packet['reviewer']['name']}")
    print(f"ROLE: {packet['reviewer']['role']}")

    print()
    print("=== EVIDENCE ===")
    print(
        f"COMPLETED TRACES: "
        f"{packet['evidence']['completed_traces']}"
    )
    print(
        f"REQUIRED: "
        f"{packet['evidence']['required_completed_traces']}"
    )
    print(
        f"REMAINING: "
        f"{packet['evidence']['remaining_traces']}"
    )
    print(
        f"STATUS: "
        f"{packet['evidence']['status']}"
    )

    print()
    print("=== GOVERNANCE ===")
    print(
        f"APPROVAL ALLOWED: "
        f"{packet['governance']['approval_allowed']}"
    )
    print(
        "AUTOMATIC APPROVAL: False"
    )
    print(
        "SYNTHETIC TRACES: False"
    )
    print(
        "PRODUCTION ACTIVATION: False"
    )
    print(
        "TELEGRAM ACTIVATION: False"
    )
    print(
        "APPROVED DATASET: False"
    )

    print()
    print("=== NEXT ACTION ===")
    print(
        f"{packet['next_action']}"
    )

    if args.write:
        print()
        print(
            f"RECORDED: {OUTPUT_FILE}"
        )
    else:
        print()
        print(
            "DRY-RUN: preparation packet not written."
        )


if __name__ == "__main__":
    main()
