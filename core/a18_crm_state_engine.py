#!/usr/bin/env python3
"""
A18 CRM State Engine v1.0

Минимальное состояние коммерческого контура A18.SYSTEMS.
"""

import json
from pathlib import Path
from datetime import datetime


CRM_FILE = Path("data/a18_crm_state.json")


def load_state():
    if not CRM_FILE.exists():
        return {
            "partners": [],
            "customers": [],
            "pilots": [],
            "events": []
        }

    with open(CRM_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    CRM_FILE.parent.mkdir(exist_ok=True)

    with open(CRM_FILE, "w", encoding="utf-8") as f:
        json.dump(
            state,
            f,
            ensure_ascii=False,
            indent=2
        )


def add_partner(name, country, partner_type):
    state = load_state()

    state["partners"].append({
        "name": name,
        "country": country,
        "type": partner_type,
        "status": "CONTACT_PENDING",
        "created": datetime.now().isoformat()
    })

    save_state(state)


def add_event(text):
    state = load_state()

    state["events"].append({
        "time": datetime.now().isoformat(),
        "event": text
    })

    save_state(state)


def show_pipeline():
    state = load_state()

    print("=== A18 CRM PIPELINE ===")
    print()

    print("PARTNERS:", len(state["partners"]))
    for p in state["partners"]:
        print(
            f"- {p['name']} | {p['country']} | {p['status']}"
        )

    print()
    print("EVENTS:", len(state["events"]))


if __name__ == "__main__":

    state = load_state()

    if not state["partners"]:
        add_partner(
            "Арида",
            "KZ",
            "1C_PARTNER"
        )

        add_event(
            "Создан первый партнёрский объект"
        )

    show_pipeline()
