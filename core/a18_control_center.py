#!/usr/bin/env python3

"""
A18.SYSTEMS
Control Center v1.0

Единая точка управления управленческим контуром.
"""

import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"

OUTPUT = LOG_DIR / "a18_control_center.json"


def load_json(name):

    path = LOG_DIR / name

    if path.exists():

        try:
            return json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return {}

    return {}


def build_control_center():

    return {

        "system":
            "A18.SYSTEMS",

        "layer":
            "Control Center",

        "timestamp":
            datetime.now().isoformat(),

        "customer":
            "Собственник предприятия",

        "mission":
            "Создать единый контур управления предприятием",


        "management_state":

            {
                "visibility":
                    "IMPROVING",

                "process_control":
                    "TRANSFORMATION",

                "decision_quality":
                    "DATA DRIVEN",

                "enterprise_status":
                    "UNDER MANAGEMENT"
            },


        "active_layers":

            [
                "Owner Intelligence",
                "Executive Audit",
                "Transformation Design",
                "Pilot Engine",
                "Effect Measurement",
                "Enterprise Memory",
                "Learning Engine"
            ],


        "current_phase":

            "Effect Validation",


        "economic_status":

            {
                "status":
                    "MEASUREMENT ACTIVE",

                "next_question":
                    "Подтверждён ли экономический эффект?"
            },


        "next_action":

            "Принятие решения собственником",


        "status":

            "CONTROL CENTER READY"

    }


def save_report(data):

    LOG_DIR.mkdir(
        exist_ok=True
    )

    OUTPUT.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


def main():

    print("\n=== A18 CONTROL CENTER v1.0 ===\n")

    data = build_control_center()

    save_report(data)

    for key, value in data.items():

        print(key.upper() + ":")

        print(value)

        print()


if __name__ == "__main__":
    main()
