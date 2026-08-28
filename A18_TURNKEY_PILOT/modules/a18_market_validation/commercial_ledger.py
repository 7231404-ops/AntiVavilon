#!/usr/bin/env python3

"""
A18 Commercial Ledger v1.4

APPEND-ONLY COMMERCIAL EVENT LEDGER.

Properties:

- deterministic event hashing
- per-chain hash isolation
- previous-event linkage
- append preflight verification
- status transition validation
- duplicate event protection
- immutable historical events
- release value snapshot
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

BASE = BASE_DIR / "data" / "market_validation"

LEDGER_DIR = BASE / "ledger"
LEDGER_FILE = LEDGER_DIR / "commercial_ledger.jsonl"


ALLOWED_TRANSITIONS = {
    "RELEASE_APPROVED": {
        None,
        "APPROVED",
    },

    "DELIVERY_CREATED": {
        None,
        "READY_TO_SEND",
    },

    "DELIVERY_SENT": {
        "READY_TO_SEND",
        "SENT",
    },

    "DEAL_CREATED": {
        None,
        "SENT",
    },

    "DEAL_CONTACTED": {
        "SENT",
        "CONTACTED",
    },

    "DEAL_MEETING": {
        "CONTACTED",
        "MEETING",
    },

    "DEAL_NEGOTIATION": {
        "MEETING",
        "NEGOTIATION",
    },

    "CONTRACT_PROPOSED": {
        "NEGOTIATION",
        "CONTRACT_PROPOSED",
    },

    "CONTRACT_SIGNED": {
        "CONTRACT_PROPOSED",
        "CONTRACT_SIGNED",
    },

    "INVOICE_CREATED": {
        "CONTRACT_SIGNED",
        "INVOICED",
    },

    "PAYMENT_PENDING": {
        "INVOICED",
        "PAYMENT_PENDING",
    },

    "PAYMENT_PARTIAL": {
        "PAYMENT_PENDING",
        "PARTIAL",
    },

    "PAYMENT_RECEIVED": {
        "INVOICE_SENT",
        "PAYMENT_PENDING",
        "PARTIAL",
        "PAID",
    },

    "DEAL_WON": {
        "PAID",
        "WON",
    },

    "DEAL_LOST": {
        "NEGOTIATION",
        "CONTRACT_PROPOSED",
        "CONTRACT_SIGNED",
        "INVOICED",
        "PAYMENT_PENDING",
        "PARTIAL",
    },
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_json(
    data: dict[str, Any],
) -> bytes:

    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_bytes(data: bytes) -> str:

    return hashlib.sha256(data).hexdigest()


def event_hash(event: dict[str, Any]) -> str:

    return sha256_bytes(
        canonical_json(event)
    )


def read_events() -> list[dict[str, Any]]:

    if not LEDGER_FILE.exists():
        return []

    events = []

    with LEDGER_FILE.open(
        "r",
        encoding="utf-8",
    ) as f:

        for line_no, line in enumerate(
            f,
            start=1,
        ):

            line = line.strip()

            if not line:
                continue

            try:
                events.append(
                    json.loads(line)
                )
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f"Invalid JSON at ledger line {line_no}: {exc}"
                )

    return events


def events_for_chain(
    chain_id: str,
) -> list[dict[str, Any]]:

    return [
        event
        for event in read_events()
        if event.get("chain_id") == chain_id
    ]


def last_hash(
    chain_id: str,
) -> str | None:

    events = events_for_chain(chain_id)

    if not events:
        return None

    return events[-1].get(
        "event_hash"
    )


def verify_chain(
    chain_id: str | None = None,
) -> bool:

    all_events = read_events()

    chains = {}

    for event in all_events:

        cid = event.get("chain_id")

        if not cid:
            print("✗ EVENT WITHOUT CHAIN_ID")
            return False

        chains.setdefault(
            cid,
            [],
        ).append(event)

    if chain_id is not None:

        if chain_id not in chains:
            print(
                f"✗ CHAIN NOT FOUND: {chain_id}"
            )
            return False

        chains = {
            chain_id: chains[chain_id]
        }

    for cid, events in chains.items():

        previous = None

        for index, event in enumerate(
            events,
            start=1,
        ):

            stored = event.get(
                "event_hash"
            )

            if not stored:
                print(
                    f"✗ {cid} EVENT {index}: "
                    "MISSING HASH"
                )
                return False

            body = dict(event)

            body.pop(
                "event_hash",
                None,
            )

            calculated = event_hash(
                body
            )

            if calculated != stored:

                print(
                    f"✗ {cid} EVENT {index}: "
                    "HASH MISMATCH"
                )

                return False

            if event.get(
                "previous_event_hash"
            ) != previous:

                print(
                    f"✗ {cid} EVENT {index}: "
                    "PREVIOUS HASH MISMATCH"
                )

                return False

            previous = stored

        print(
            f"✓ CHAIN {cid}: "
            f"{len(events)} EVENTS"
        )

        print(
            f"✓ HEAD: {previous}"
        )

    return True


def load_release(
    release_id: str,
) -> dict[str, Any]:

    path = (
        BASE
        / "releases"
        / release_id
        / "release.json"
    )

    if not path.exists():

        raise SystemExit(
            f"❌ RELEASE NOT FOUND: {release_id}"
        )

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def release_value(
    release: dict[str, Any],
) -> dict[str, Any]:

    validated = release.get(
        "validated_result",
        {}
    )

    economic = release.get(
        "economic_value",
        {}
    )

    return {
        "improvement_percent":
            validated.get(
                "improvement_percent"
            ),

        "monthly_kzt":
            economic.get(
                "monthly_kzt"
            ),

        "annual_kzt":
            economic.get(
                "annual_kzt"
            ),
    }


def validate_transition(
    event: str,
    from_status: str | None,
    to_status: str | None,
) -> None:

    if event not in ALLOWED_TRANSITIONS:
        raise SystemExit(
            f"❌ UNKNOWN EVENT: {event}"
        )

    allowed_from = ALLOWED_TRANSITIONS[event]

    if from_status not in allowed_from:

        allowed = ", ".join(
            str(x)
            for x in sorted(
                (
                    str(x)
                    for x in allowed_from
                )
            )
        )

        raise SystemExit(
            f"❌ INVALID TRANSITION: "
            f"{from_status} → {to_status} "
            f"for {event}; "
            f"allowed FROM: {allowed}"
        )


def duplicate_exists(
    *,
    chain_id: str,
    event: str,
    object_id: str,
) -> bool:

    for item in events_for_chain(chain_id):

        if (
            item.get("event") == event
            and item.get("object_id")
            == object_id
        ):
            return True

    return False


def append_event(
    *,
    chain_id: str,
    release_id: str,
    event: str,
    object_id: str,
    proof_id: str | None = None,
    from_status: str | None = None,
    to_status: str | None = None,
    value_snapshot: dict[str, Any] | None = None,
    actor: str = "A18.SYSTEMS",
) -> dict[str, Any]:

    LEDGER_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Existing chain MUST be valid
    if events_for_chain(chain_id):

        if not verify_chain(chain_id):

            raise SystemExit(
                "❌ REFUSING APPEND: "
                "CHAIN INTEGRITY FAILED"
            )

    validate_transition(
        event,
        from_status,
        to_status,
    )

    if duplicate_exists(
        chain_id=chain_id,
        event=event,
        object_id=object_id,
    ):

        raise SystemExit(
            "❌ DUPLICATE EVENT REFUSED"
        )

    previous_hash = last_hash(
        chain_id
    )

    event_data = {
        "event_version": "1.4",

        "event_id":
            "evt_"
            + datetime.now(
                timezone.utc
            ).strftime(
                "%Y%m%d%H%M%S%f"
            ),

        "timestamp": now(),

        "chain_id": chain_id,

        "release_id": release_id,

        "proof_id": proof_id,

        "object_id": object_id,

        "event": event,

        "from_status": from_status,

        "to_status": to_status,

        "value_snapshot":
            value_snapshot or {},

        "actor": actor,

        "previous_event_hash":
            previous_hash,
    }

    event_data["event_hash"] = event_hash(
        event_data
    )

    with LEDGER_FILE.open(
        "a",
        encoding="utf-8",
    ) as f:

        f.write(
            json.dumps(
                event_data,
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n"
        )

    return event_data


def bootstrap_release(
    release_id: str,
) -> None:

    release = load_release(
        release_id
    )

    chain_id = (
        f"commercial_{release_id}"
    )

    if events_for_chain(chain_id):

        print(
            "❌ CHAIN ALREADY EXISTS"
        )

        return

    append_event(
        chain_id=chain_id,
        release_id=release_id,
        event="RELEASE_APPROVED",
        object_id=release_id,
        proof_id=release.get(
            "proof_id"
        ),
        from_status=None,
        to_status="APPROVED",
        value_snapshot=release_value(
            release
        ),
    )

    print(
        "✓ RELEASE_APPROVED"
    )


def add_chain_event(
    release_id: str,
    event: str,
    object_id: str,
    from_status: str | None,
    to_status: str,
) -> None:

    release = load_release(
        release_id
    )

    chain_id = (
        f"commercial_{release_id}"
    )

    result = append_event(
        chain_id=chain_id,
        release_id=release_id,
        event=event,
        object_id=object_id,
        proof_id=release.get(
            "proof_id"
        ),
        from_status=from_status,
        to_status=to_status,
        value_snapshot=release_value(
            release
        ),
    )

    print("✓ EVENT APPENDED")
    print("EVENT:", result["event"])
    print("OBJECT:", result["object_id"])
    print("STATE:",
          result["from_status"],
          "→",
          result["to_status"])
    print("HASH:", result["event_hash"])


def show(
    release_id: str | None = None,
) -> None:

    events = read_events()

    if release_id:

        events = [
            e
            for e in events
            if e.get(
                "release_id"
            ) == release_id
        ]

    if not events:

        print("LEDGER EMPTY")
        return

    for index, event in enumerate(
        events,
        start=1,
    ):

        print()
        print(
            f"--- EVENT {index} ---"
        )

        print(
            "EVENT:",
            event.get("event"),
        )

        print(
            "OBJECT:",
            event.get("object_id"),
        )

        print(
            "STATUS:",
            event.get("from_status"),
            "→",
            event.get("to_status"),
        )

        print(
            "HASH:",
            event.get("event_hash"),
        )


def main() -> int:

    if len(sys.argv) < 2:

        print(
            "Usage:"
        )

        print(
            "commercial_ledger.py "
            "verify [CHAIN_ID]"
        )

        print(
            "commercial_ledger.py "
            "show [RELEASE_ID]"
        )

        print(
            "commercial_ledger.py "
            "bootstrap RELEASE_ID"
        )

        print(
            "commercial_ledger.py "
            "append RELEASE EVENT OBJECT "
            "FROM_STATUS TO_STATUS"
        )

        return 1

    command = sys.argv[1]

    if command == "verify":

        chain = (
            sys.argv[2]
            if len(sys.argv) > 2
            else None
        )

        return (
            0
            if verify_chain(chain)
            else 2
        )

    if command == "show":

        release = (
            sys.argv[2]
            if len(sys.argv) > 2
            else None
        )

        show(release)
        return 0

    if command == "bootstrap":

        if len(sys.argv) != 3:
            return 1

        bootstrap_release(
            sys.argv[2]
        )

        return 0

    if command == "append":

        if len(sys.argv) != 7:

            print(
                "Usage:"
            )

            print(
                "append RELEASE EVENT "
                "OBJECT FROM_STATUS TO_STATUS"
            )

            return 1

        add_chain_event(
            sys.argv[2],
            sys.argv[3],
            sys.argv[4],
            (
                None
                if sys.argv[5] == "NONE"
                else sys.argv[5]
            ),
            sys.argv[6],
        )

        return 0

    print(
        f"❌ UNKNOWN COMMAND: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
