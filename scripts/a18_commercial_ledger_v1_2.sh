#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

cd ~/AntiVavilon

MOD="modules/a18_market_validation"
BASE="data/market_validation"
LEDGER_DIR="$BASE/ledger"
LEDGER="$LEDGER_DIR/commercial_ledger.jsonl"
BACKUP="backups/commercial_ledger_v1_2"

mkdir -p "$LEDGER_DIR" "$BACKUP"

echo "======================================"
echo "A18 COMMERCIAL LEDGER v1.2"
echo "======================================"

echo
echo "=== 1. BACKUP ==="

TS="$(date -u +%Y%m%d_%H%M%S)"

if [ -f "$LEDGER" ]; then
    cp "$LEDGER" \
       "$BACKUP/commercial_ledger_$TS.jsonl"
    echo "✓ EXISTING LEDGER BACKED UP"
else
    echo "✓ NO EXISTING LEDGER"
fi

echo
echo "=== 2. CREATE LEDGER MODULE ==="

cat > "$MOD/commercial_ledger.py" <<'PY'
#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

LEDGER_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "ledger"
)

LEDGER_FILE = (
    LEDGER_DIR
    / "commercial_ledger.jsonl"
)


def now() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def canonical_json(
    data: dict[str, Any],
) -> bytes:

    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_bytes(
    data: bytes,
) -> str:

    return hashlib.sha256(
        data
    ).hexdigest()


def event_hash(
    event: dict[str, Any],
) -> str:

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

        for line in f:

            line = line.strip()

            if not line:
                continue

            events.append(
                json.loads(line)
            )

    return events


def last_hash() -> str | None:

    events = read_events()

    if not events:
        return None

    return events[-1].get(
        "event_hash"
    )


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

    previous_hash = last_hash()

    event_data = {
        "event_version": "1.0",
        "event_id": (
            f"evt_"
            f"{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
        ),
        "timestamp": now(),
        "chain_id": chain_id,
        "release_id": release_id,
        "proof_id": proof_id,
        "object_id": object_id,
        "event": event,
        "from_status": from_status,
        "to_status": to_status,
        "value_snapshot": value_snapshot or {},
        "actor": actor,
        "previous_event_hash": previous_hash,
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


def verify_chain() -> bool:

    events = read_events()

    previous_hash = None

    for index, event in enumerate(
        events,
        start=1,
    ):

        stored_hash = event.get(
            "event_hash"
        )

        if not stored_hash:
            print(
                f"✗ EVENT {index}: "
                "MISSING HASH"
            )
            return False

        body = dict(event)

        body.pop(
            "event_hash",
            None,
        )

        calculated_hash = event_hash(
            body
        )

        if calculated_hash != stored_hash:

            print(
                f"✗ EVENT {index}: "
                "HASH MISMATCH"
            )

            print(
                "Expected:",
                stored_hash,
            )

            print(
                "Calculated:",
                calculated_hash,
            )

            return False

        if (
            event.get(
                "previous_event_hash"
            )
            != previous_hash
        ):

            print(
                f"✗ EVENT {index}: "
                "PREVIOUS HASH MISMATCH"
            )

            return False

        previous_hash = stored_hash

    print(
        f"✓ LEDGER EVENTS: {len(events)}"
    )

    print(
        "✓ HASH CHAIN INTEGRITY"
    )

    if events:
        print(
            "HEAD:",
            events[-1]["event_hash"],
        )

    return True


def load_release(
    release_id: str,
) -> dict[str, Any]:

    path = (
        BASE_DIR
        / "data"
        / "market_validation"
        / "releases"
        / release_id
        / "release.json"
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


def bootstrap_release(
    release_id: str,
) -> None:

    release = load_release(
        release_id
    )

    chain_id = (
        f"commercial_{release_id}"
    )

    existing = read_events()

    if existing:

        print(
            "❌ LEDGER ALREADY CONTAINS EVENTS"
        )

        print(
            "Use 'show' or 'verify'."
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
        to_status=release.get(
            "status"
        ),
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
    to_status: str | None,
) -> None:

    release = load_release(
        release_id
    )

    event_data = append_event(
        chain_id=(
            f"commercial_{release_id}"
        ),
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

    print(
        "✓ EVENT APPENDED"
    )

    print(
        "Event:",
        event_data["event"],
    )

    print(
        "Hash:",
        event_data["event_hash"],
    )


def show() -> None:

    events = read_events()

    if not events:

        print(
            "LEDGER EMPTY"
        )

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
            "ID:",
            event.get("event_id"),
        )

        print(
            "TIME:",
            event.get("timestamp"),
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
            "VALUE:",
            event.get(
                "value_snapshot"
            ),
        )

        print(
            "PREVIOUS:",
            event.get(
                "previous_event_hash"
            ),
        )

        print(
            "HASH:",
            event.get(
                "event_hash"
            ),
        )


def main() -> int:

    if len(sys.argv) < 2:

        print(
            "Usage:"
        )

        print(
            "commercial_ledger.py "
            "bootstrap|append|verify|show ..."
        )

        return 1

    command = sys.argv[1]

    if command == "bootstrap":

        if len(sys.argv) < 3:
            return 1

        bootstrap_release(
            sys.argv[2]
        )

        return 0

    if command == "append":

        if len(sys.argv) < 6:
            print(
                "Usage:"
            )

            print(
                "append RELEASE EVENT "
                "OBJECT FROM_STATUS TO_STATUS"
            )

            return 1

        release_id = sys.argv[2]
        event = sys.argv[3]
        object_id = sys.argv[4]
        from_status = sys.argv[5]
        to_status = sys.argv[6]

        add_chain_event(
            release_id,
            event,
            object_id,
            from_status,
            to_status,
        )

        return 0

    if command == "verify":

        return (
            0
            if verify_chain()
            else 2
        )

    if command == "show":

        show()

        return 0

    print(
        f"❌ UNKNOWN COMMAND: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
PY

chmod +x "$MOD/commercial_ledger.py"

echo "✓ LEDGER MODULE CREATED"

echo
echo "=== 3. COMPILE ==="

python3 -m py_compile \
    "$MOD/commercial_ledger.py"

echo "✓ COMPILE PASS"

echo
echo "=== 4. BOOTSTRAP RELEASE ==="

python3 \
    "$MOD/commercial_ledger.py" \
    bootstrap release_0001

echo
echo "=== 5. DELIVERY CREATED ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DELIVERY_CREATED \
    delivery_release_0001 \
    NONE \
    READY_TO_SEND

echo
echo "=== 6. DELIVERY SENT ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DELIVERY_SENT \
    delivery_release_0001 \
    READY_TO_SEND \
    SENT

echo
echo "=== 7. DEAL CREATED ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DEAL_CREATED \
    deal_release_0001 \
    NONE \
    SENT

echo
echo "=== 8. DEAL CONTACTED ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DEAL_CONTACTED \
    deal_release_0001 \
    SENT \
    CONTACTED

echo
echo "=== 9. DEAL MEETING ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DEAL_MEETING \
    deal_release_0001 \
    CONTACTED \
    MEETING

echo
echo "=== 10. DEAL NEGOTIATION ==="

python3 \
    "$MOD/commercial_ledger.py" \
    append \
    release_0001 \
    DEAL_NEGOTIATION \
    deal_release_0001 \
    MEETING \
    NEGOTIATION

echo
echo "=== 11. VERIFY LEDGER ==="

python3 \
    "$MOD/commercial_ledger.py" \
    verify

echo
echo "=== 12. SHOW LEDGER ==="

python3 \
    "$MOD/commercial_ledger.py" \
    show

echo
echo "=== 13. CROSS-CHECK BUSINESS OBJECT ==="

python3 - <<'PY'
import json
from pathlib import Path

base = Path(
    "data/market_validation"
)

ledger = (
    base
    / "ledger"
    / "commercial_ledger.jsonl"
)

deal = json.loads(
    (
        base
        / "deals"
        / "release_0001"
        / "deal.json"
    ).read_text(
        encoding="utf-8"
    )
)

events = []

for line in ledger.read_text(
    encoding="utf-8"
).splitlines():

    if line.strip():
        events.append(
            json.loads(line)
        )

assert events

last = events[-1]

assert last["release_id"] == "release_0001"

assert last["object_id"] == \
    deal["deal_id"]

assert last["event"] == \
    "DEAL_NEGOTIATION"

assert last["to_status"] == \
    deal["status"]

expected = {
    "improvement_percent":
        69.445,

    "monthly_kzt":
        312500.0,

    "annual_kzt":
        3750000.0,
}

assert last["value_snapshot"] == expected

print(
    "✓ LEDGER → DEAL STATUS"
)

print(
    "✓ LEDGER → DEAL VALUE"
)

print(
    "✓ BUSINESS OBJECT CROSS-CHECK PASS"
)
PY

echo
echo "======================================"
echo "A18 COMMERCIAL LEDGER v1.2"
echo "======================================"
echo "APPEND-ONLY BASELINE: PASS"
echo "HASH CHAIN: PASS"
echo "BUSINESS CROSS-CHECK: PASS"
echo "======================================"
