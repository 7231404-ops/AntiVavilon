#!/usr/bin/env python3

import json
import subprocess
from pathlib import Path

SERVICE_DIRS = [
    "/data/data/com.termux/files/usr/var/service",
    "/data/data/com.termux/files/usr/var/sv",
]

def list_services():
    services = []

    for root in SERVICE_DIRS:
        p = Path(root)
        if not p.exists():
            continue

        for service in sorted(p.iterdir()):
            if not service.is_dir():
                continue

            try:
                result = subprocess.run(
                    ["sv", "status", service.name],
                    capture_output=True,
                    text=True,
                    timeout=3,
                )

                status = result.stdout.strip()

                if status.startswith("run:"):
                    state = "RUNNING"
                elif status.startswith("down:"):
                    state = "DOWN"
                else:
                    state = "UNKNOWN"

            except Exception:
                state = "UNKNOWN"
                status = ""

            services.append(
                {
                    "name": service.name,
                    "state": state,
                    "raw": status,
                }
            )

    return services


def print_table(data):
    print()
    print("A18.SYSTEMS SERVICES")
    print()

    running = 0

    for item in data:
        print(f"{item['name']:<32} {item['state']}")

        if item["state"] == "RUNNING":
            running += 1

    print()
    print(f"Running : {running}")
    print(f"Total    : {len(data)}")


if __name__ == "__main__":
    services = list_services()

    print_table(services)

    print()
    print(json.dumps(services, indent=2, ensure_ascii=False))
