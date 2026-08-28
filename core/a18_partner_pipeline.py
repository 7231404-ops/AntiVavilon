#!/usr/bin/env python3
"""
A18 Partner Pipeline v1.0

Управление партнёрской воронкой A18.SYSTEMS.
"""

import json
from pathlib import Path


REGISTRY = Path("a18_go_to_market/partners/partner_registry.json")


def load_registry():
    if not REGISTRY.exists():
        return {"partners": []}

    with open(REGISTRY, "r", encoding="utf-8") as f:
        return json.load(f)


def print_pipeline():

    data = load_registry()

    print("=== A18 PARTNER PIPELINE ===")
    print()

    partners = data.get("partners", [])

    for p in partners:
        print(
            f"""
Partner:
  Name: {p.get('name')}
  Type: {p.get('type')}
  Country: {p.get('country')}
  Status: {p.get('status')}
  Priority: {p.get('priority')}
  Potential: {p.get('potential')}
  Next: {p.get('next_action')}
"""
        )

    print("TOTAL PARTNERS:", len(partners))


if __name__ == "__main__":
    print_pipeline()
