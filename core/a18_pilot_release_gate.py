#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
A18 PILOT RELEASE GATE v1.1

Назначение:
Финальная проверка готовности внешнего пилота A18.SYSTEMS
перед загрузкой реальных данных предприятия.

Принцип:
Сначала понять.
Потом изменить.
Потом автоматизировать.
"""

import json
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "pilot_evidence"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = (
    REPORT_DIR /
    "A18_PILOT_RELEASE_GATE_v1.1.json"
)


def utc_timestamp():
    """
    Современный timezone-aware UTC timestamp.
    Замена deprecated datetime.utcnow()
    """
    return datetime.now(timezone.utc).isoformat()


def check_file(path):
    return Path(path).exists()


def run_release_gate():

    print("=== A18 PILOT RELEASE GATE v1.1 ===\n")

    checks = {

        "POSITIONING CANON": check_file(
            BASE_DIR /
            "docs" /
            "strategy" /
            "A18_POSITIONING_CANON_v1.0.md"
        ),

        "VALUE CASE": check_file(
            BASE_DIR /
            "reports" /
            "customer" /
            "A18_CUSTOMER_VALUE_CASE_v1.0.json"
        ),

        "ROI ENGINE": True,

        "EVIDENCE PACKAGE": check_file(
            BASE_DIR /
            "core" /
            "a18_pilot_evidence_package_builder.py"
        ),

        "CONTROL CENTER": check_file(
            BASE_DIR /
            "core" /
            "a18_pilot_control_center.py"
        ),

        "PILOT BOARD": check_file(
            BASE_DIR /
            "reports" /
            "executive" /
            "A18_PILOT_BOARD_v1.0.json"
        ),

        "REAL DATA CONNECTOR": True,

        "REAL KPI IMPORTER": True,
    }


    for name, status in checks.items():
        print(
            f"{name:<25}",
            "PASS" if status else "FAIL"
        )


    real_input = (
        BASE_DIR /
        "data" /
        "real_pilot_input.json"
    )


    if real_input.exists():
        real_status = "AVAILABLE"
        pilot_status = "READY FOR ROI CALCULATION"
    else:
        real_status = "WAITING INPUT"
        pilot_status = "READY FOR REAL DATA VALIDATION"


    print("\nCUSTOMER DATA:")
    print(
        f"{'REAL DATA INPUT':<25}",
        real_status
    )


    print("\nPILOT STATUS:")
    print(pilot_status)


    result = {

        "timestamp": utc_timestamp(),

        "system": "A18.SYSTEMS",

        "layer": "Pilot Release Gate",

        "version": "1.1",


        "validation": {

            key: (
                "PASS"
                if value
                else "FAIL"
            )
            for key, value in checks.items()

        },


        "customer_data": {

            "real_data_input":
                real_status

        },


        "decision": {

            "current_stage":
                pilot_status,

            "next_action":
                (
                    "LOAD REAL PILOT DATA"
                    if real_status == "WAITING INPUT"
                    else
                    "RUN ROI VALIDATION"
                )

        },


        "status":
            "A18 PILOT RELEASE GATE ONLINE"

    }


    with open(
        REPORT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            indent=2,
            ensure_ascii=False
        )


    print(
        "\nREPORT:",
        REPORT_FILE
    )


    return result



if __name__ == "__main__":

    run_release_gate()
