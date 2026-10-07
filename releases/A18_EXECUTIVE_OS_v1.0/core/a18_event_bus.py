#!/usr/bin/env python3

"""
A18.SYSTEMS
Event Bus v1.0

Единая шина управленческих событий.
"""

import json
from datetime import datetime


EVENTS = []


def publish_event(
    event_type,
    source,
    message,
    severity="INFO"
):

    event = {

        "event_id":
            datetime.now().strftime("%Y%m%d%H%M%S"),

        "timestamp":
            datetime.now().isoformat(),

        "system":
            "A18.SYSTEMS",

        "event_type":
            event_type,

        "source":
            source,

        "severity":
            severity,

        "message":
            message
    }

    EVENTS.append(event)

    return event


def build_event_stream():

    publish_event(
        "AUDIT_READY",
        "Executive Audit",
        "Executive Audit готов к запуску",
        "INFO"
    )

    publish_event(
        "PILOT_READY",
        "Pilot Engine",
        "Пилотный контур готов к проверке",
        "INFO"
    )

    publish_event(
        "EFFECT_MEASUREMENT_ACTIVE",
        "Effect Measurement",
        "Измерение экономического эффекта активно",
        "INFO"
    )

    publish_event(
        "OWNER_DECISION_REQUIRED",
        "Control Center",
        "Требуется управленческое решение собственника",
        "HIGH"
    )


def main():

    print("\n=== A18 EVENT BUS v1.0 ===\n")

    build_event_stream()

    print(
        json.dumps(
            {
                "system":
                    "A18.SYSTEMS",

                "layer":
                    "Event Bus",

                "events":
                    EVENTS,

                "status":
                    "EVENT BUS ONLINE"
            },
            ensure_ascii=False,
            indent=4
        )
    )


if __name__ == "__main__":
    main()
