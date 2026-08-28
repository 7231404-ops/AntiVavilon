#!/usr/bin/env python3

"""
A18 OS — Process Human Review Gate v1.9

Governance layer:
EVIDENCE
  -> HUMAN REVIEW
  -> APPROVED / REJECTED
  -> AUDIT RECORD

Rules:
- no synthetic traces;
- no modification of execution traces;
- no modification of management decision ledger;
- systemic approval is impossible without sufficient evidence;
- every review has reviewer identity;
- review records are append-only JSONL.
"""

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path("data/market_validation")

EVIDENCE_MODULE = (
    Path("modules/a18_market_validation")
    / "process_evidence_gate.py"
)

REVIEW_LEDGER = (
    BASE_DIR /
    "process_human_reviews.jsonl"
)


def now_iso():
    return datetime.now(
        timezone.utc
    ).isoformat()


def load_traces():
    trace_file = (
        BASE_DIR /
        "process_execution_traces.json"
    )

    if not trace_file.exists():
        raise SystemExit(
            f"ERROR: trace file not found: {trace_file}"
        )

    try:
        data = json.loads(
            trace_file.read_text(
                encoding="utf-8"
            )
        )
    except json.JSONDecodeError:
        raise SystemExit(
            f"ERROR: invalid JSON: {trace_file}"
        )

    if not isinstance(data, list):
        raise SystemExit(
            "ERROR: trace file must contain a list"
        )

    return data


def completed_traces(traces):
    return sum(
        1
        for trace in traces
        if trace.get("events")
        and trace["events"][-1].get(
            "stage"
        ) == "COMPLETED"
    )


def build_evidence_snapshot():
    traces = load_traces()

    count = completed_traces(
        traces
    )

    return {
        "completed_traces": count,
        "evidence_status": (
            "INSUFFICIENT"
            if count < 3
            else "REVIEWABLE"
        ),
    }


def build_review(
    reviewer,
    decision,
    note,
):
    evidence = build_evidence_snapshot()

    requested_decision = decision.upper()

    if requested_decision == "APPROVE_SYSTEMIC":

        if (
            evidence["evidence_status"]
            != "REVIEWABLE"
        ):
            final_decision = (
                "REJECTED_INSUFFICIENT_EVIDENCE"
            )
            governance = "BLOCKED"

        else:
            final_decision = (
                "APPROVED_SYSTEMIC"
            )
            governance = "ALLOWED"

    elif requested_decision == "REJECT":

        final_decision = "REJECTED"
        governance = "BLOCKED"

    else:
        raise SystemExit(
            "ERROR: decision must be "
            "APPROVE_SYSTEMIC or REJECT"
        )

    return {
        "review_id":
            f"review_{uuid.uuid4().hex[:12]}",
        "timestamp":
            now_iso(),
        "reviewer":
            reviewer,
        "requested_decision":
            requested_decision,
        "final_decision":
            final_decision,
        "governance":
            governance,
        "evidence_snapshot":
            evidence,
        "note":
            note,
    }


def append_review(record):

    BASE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with REVIEW_LEDGER.open(
        "a",
        encoding="utf-8",
    ) as handle:

        handle.write(
            json.dumps(
                record,
                ensure_ascii=False,
            )
            + "\n"
        )


def cmd_review(args):

    if not args.reviewer.strip():
        raise SystemExit(
            "ERROR: reviewer is required"
        )

    record = build_review(
        args.reviewer.strip(),
        args.decision,
        args.note.strip(),
    )

    if args.commit:
        append_review(record)

    print(
        "======================================"
    )
    print(
        "A18 PROCESS HUMAN REVIEW — v1.9"
    )
    print(
        "======================================"
    )

    print()
    print(
        f"REVIEW ID: "
        f"{record['review_id']}"
    )

    print(
        f"REVIEWER: "
        f"{record['reviewer']}"
    )

    print()
    print(
        "=== EVIDENCE SNAPSHOT ==="
    )

    print(
        f"COMPLETED TRACES: "
        f"{record['evidence_snapshot']['completed_traces']}"
    )

    print(
        f"EVIDENCE: "
        f"{record['evidence_snapshot']['evidence_status']}"
    )

    print()
    print(
        "=== GOVERNANCE DECISION ==="
    )

    print(
        f"REQUESTED: "
        f"{record['requested_decision']}"
    )

    print(
        f"FINAL: "
        f"{record['final_decision']}"
    )

    print(
        f"GOVERNANCE: "
        f"{record['governance']}"
    )

    print()
    print(
        "NOTE:"
    )

    print(
        record["note"]
    )

    print()
    print(
        "=== DATA SAFETY ==="
    )

    print(
        "EXECUTION TRACES: READ-ONLY"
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

    print()

    if args.commit:
        print(
            f"RECORDED: {REVIEW_LEDGER}"
        )
    else:
        print(
            "DRY-RUN: review not recorded."
        )


def cmd_list(args):

    if not REVIEW_LEDGER.exists():
        print(
            "No human reviews recorded."
        )
        return

    print(
        "======================================"
    )
    print(
        "A18 PROCESS HUMAN REVIEW — LEDGER"
    )
    print(
        "======================================"
    )

    count = 0

    for line in REVIEW_LEDGER.read_text(
        encoding="utf-8"
    ).splitlines():

        try:
            record = json.loads(line)
        except Exception:
            continue

        count += 1

        print()

        print(
            f"{record.get('timestamp')} | "
            f"{record.get('reviewer')} | "
            f"{record.get('final_decision')} | "
            f"{record.get('governance')}"
        )

        print(
            f"  Evidence: "
            f"{record.get('evidence_snapshot', {}).get('evidence_status')}"
        )

    print()

    print(
        f"REVIEWS: {count}"
    )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "A18 Process Human Review Gate v1.9"
        )
    )

    sub = parser.add_subparsers(
        dest="command",
        required=True,
    )

    review = sub.add_parser(
        "review"
    )

    review.add_argument(
        "--reviewer",
        required=True,
    )

    review.add_argument(
        "--decision",
        required=True,
        choices=[
            "APPROVE_SYSTEMIC",
            "REJECT",
        ],
    )

    review.add_argument(
        "--note",
        required=True,
    )

    review.add_argument(
        "--commit",
        action="store_true",
    )

    review.set_defaults(
        func=cmd_review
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
