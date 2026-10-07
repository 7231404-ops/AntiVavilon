#!/usr/bin/env python3

"""
A18.SYSTEMS
Owner Command Center v1.0

Executive decision interface for enterprise owner.
"""

import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"

STATE_FILE = LOG_DIR / "a18_live_state.json"

OUTPUT = LOG_DIR / "a18_owner_command_center.json"


def load_state():

    if STATE_FILE.exists():

        try:
            return json.loads(
                STATE_FILE.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:
            return {}

    return {}



def build_command_center():

    state = load_state()

    command_center = {

        "timestamp":
            datetime.now().isoformat(),

        "system":
            "A18.SYSTEMS",

        "layer":
            "Owner Command Center",

        "customer":
            "Собственник предприятия",


        "enterprise_status": {

            "status":
                state.get(
                    "enterprise_state",
                    {}
                ).get(
                    "management",
                    "UNKNOWN"
                ),

            "model":
                state.get(
                    "enterprise_state",
                    {}
                ).get(
                    "model",
                    "UNKNOWN"
                ),

            "control_center":
                state.get(
                    "enterprise_state",
                    {}
                ).get(
                    "control_center",
                    "UNKNOWN"
                )
        },


        "operational_state": {

            "pilot":
                state.get(
                    "pilot_state",
                    {}
                ),

            "economic_validation":
                state.get(
                    "economic_state",
                    {}
                )
        },


        "decision_panel": {

            "decision_required":
                True,

            "current_question":
                "Запустить пилотное изменение?",

            "owner_action":
                "Подтвердить начало пилота"
        },


        "risks": [

            "Недостаточно фактических операционных данных",

            "Не подтверждён реальный экономический эффект"

        ],


        "opportunities": [

            "Снижение операционных потерь",

            "Повышение прозрачности процессов",

            "Масштабирование успешных изменений"

        ],


        "next_action":

            "OWNER DECISION REQUIRED",


        "status":

            "A18 OWNER COMMAND CENTER ONLINE"

    }


    OUTPUT.write_text(
        json.dumps(
            command_center,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


    return command_center



if __name__ == "__main__":

    print("\n=== A18 OWNER COMMAND CENTER v1.0 ===\n")

    result = build_command_center()

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        )
    )

    print(
        "\nREPORT:",
        OUTPUT
    )
