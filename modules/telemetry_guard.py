#!/usr/bin/env python3
import json
import os
from collections import Counter
from pathlib import Path

LOG_FILE = Path.home() / "AntiVavilon" / "logs" / "telemetry.jsonl"

class TelemetryGuard:
    def __init__(self, log_path=LOG_FILE):
        self.log_path = Path(log_path)

    def inspect_and_audit(self):
        if not self.log_path.exists():
            return {"status": "EMPTY", "total_events": 0, "events": {}, "screens": {}}

        events = Counter()
        screens = Counter()
        total = 0

        with open(self.log_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                    ev = payload.get("event", "unknown")
                    events[ev] += 1
                    total += 1
                    if "meta" in payload and isinstance(payload["meta"], dict) and "screen" in payload["meta"]:
                        screens[payload["meta"]["screen"]] += 1
                except Exception:
                    continue

        return {
            "status": "VERIFIED" if total > 0 else "IDLE",
            "total_events": total,
            "events": dict(events),
            "screens": dict(screens)
        }

if __name__ == "__main__":
    guard = TelemetryGuard()
    print(json.dumps(guard.inspect_and_audit(), indent=2, ensure_ascii=False))
