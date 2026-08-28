#!/usr/bin/env python3
"""
A18 Business Control Center v1.0

Единая точка контроля коммерческого состояния A18.SYSTEMS.
"""

import json
from pathlib import Path


STATE_FILE = Path("data/a18_business_state.json")


def load_state():
    if not STATE_FILE.exists():
        return {
            "partners": [],
            "pilots": [],
            "roi_cases": [],
            "contracts": []
        }

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    state = load_state()

    partners = state.get("partners", [])
    pilots = state.get("pilots", [])
    roi_cases = state.get("roi_cases", [])
    contracts = state.get("contracts", [])

    waiting = len([
        p for p in partners
        if p.get("status") in [
            "CONTACT_PENDING",
            "WAITING_REPLY"
        ]
    ])

    print("=== A18 BUSINESS CONTROL CENTER ===")
    print()

    print("Пилоты:", len(pilots))
    print("Партнёры:", len(partners))
    print("Ожидают ответа:", waiting)
    print("ROI-кейсы:", len(roi_cases))
    print("Контракты:", len(contracts))

    print()
    print("NEXT ACTIONS")

    for p in partners:
        print(
            "-",
            p.get("name"),
            "->",
            p.get("next_action")
        )


if __name__ == "__main__":
    main()
