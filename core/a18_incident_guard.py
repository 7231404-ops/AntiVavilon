#!/usr/bin/env python3

import json
import subprocess
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"

WATCHDOG_STATE = LOG_DIR / "a18_executive_watchdog.json"

INCIDENT_LOG = LOG_DIR / "a18_incidents.log"

STATE_FILE = LOG_DIR / "a18_incident_state.json"


SERVICES = [
    "a18-executive-scheduler",
    "a18-executive-watchdog"
]


def log(message):

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        INCIDENT_LOG,
        "a",
        encoding="utf-8"
    ) as f:
        f.write(
            f"[{stamp}] {message}\n"
        )


def save_state(data):

    STATE_FILE.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def restart_service(service):

    try:

        result = subprocess.run(
            [
                "sv",
                "restart",
                service
            ],
            capture_output=True,
            text=True
        )

        return result.returncode == 0


    except Exception:

        return False



def check_watchdog():

    if not WATCHDOG_STATE.exists():

        return {
            "status": "ERROR",
            "reason": "watchdog_state_missing"
        }


    try:

        data = json.loads(
            WATCHDOG_STATE.read_text(
                encoding="utf-8"
            )
        )

        return data


    except Exception as e:

        return {
            "status": "ERROR",
            "reason": str(e)
        }



def analyze():

    watchdog = check_watchdog()

    incidents = []


    if watchdog.get("A18_SYSTEMS") != "ONLINE":

        incidents.append(
            "A18_SYSTEMS status abnormal"
        )


    checks = watchdog.get(
        "checks",
        {}
    )


    for name, item in checks.items():

        if isinstance(item, dict):

            if item.get("status") not in [
                "ONLINE"
            ]:

                incidents.append(
                    f"{name} DOWN"
                )


    return incidents



def main():

    print(
        "=== A18 INCIDENT GUARD v1.0 ==="
    )


    incidents = analyze()


    result = {

        "timestamp":
            datetime.now().isoformat(),

        "status":
            "CLEAN" if not incidents else "INCIDENT",

        "incidents":
            incidents
    }


    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        )
    )


    save_state(result)


    if incidents:

        for incident in incidents:

            log(
                "INCIDENT: " + incident
            )


        for service in SERVICES:

            log(
                f"RECOVERY ATTEMPT: {service}"
            )

            if restart_service(service):

                log(
                    f"RECOVERY SUCCESS: {service}"
                )

            else:

                log(
                    f"RECOVERY FAILED: {service}"
                )

    else:

        log(
            "SYSTEM HEALTH CLEAN"
        )


if __name__ == "__main__":

    main()
