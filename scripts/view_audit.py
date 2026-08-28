#!/usr/bin/env python3
"""Читает canonical_writer_guard.jsonl и выводит таблицу событий."""
import json, sys
from pathlib import Path
from datetime import datetime

AUDIT_FILE = Path("modules/a18_market_validation/authority/canonical_writer_guard.jsonl")

def main():
    if not AUDIT_FILE.exists():
        print("Файл аудита не найден")
        return

    events = []
    with open(AUDIT_FILE) as f:
        for line in f:
            line = line.strip()
            if line:
                events.append(json.loads(line))

    if len(sys.argv) > 1:
        artifact_filter = sys.argv[1]
        events = [e for e in events if e.get("artifact") == artifact_filter]

    if len(sys.argv) > 2:
        date_filter = sys.argv[2]  # YYYY-MM-DD
        events = [e for e in events if e.get("timestamp", "").startswith(date_filter)]

    print(f"{'Timestamp':<22} {'Event':<20} {'Artifact':<10} {'Writer':<30} {'Details'}")
    print("-" * 110)
    for e in events:
        ts = e.get("timestamp", "")
        event = e.get("event", "")
        artifact = e.get("artifact", "")
        writer = e.get("writer_id", "")
        extra = ""
        if event == "CANONICAL_WRITE":
            extra = f"hash={e.get('content_sha256','')[:12]}..."
        elif event == "DENY_UNAUTHORIZED_WRITER":
            extra = f"allowed={e.get('allowed',[])}"
        print(f"{ts:<22} {event:<20} {artifact:<10} {writer:<30} {extra}")

if __name__ == "__main__":
    main()
