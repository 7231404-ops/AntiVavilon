#!/usr/bin/env python3
"""
A18 Partner Pipeline Dashboard v1.0
Считывает все opportunity.json из a18_go_to_market/partners/*/
и выводит сводную таблицу.
"""
import os, json, glob
from datetime import datetime

PIPELINE_DIR = "a18_go_to_market/partners"
files = glob.glob(f"{PIPELINE_DIR}/*/opportunity.json")

if not files:
    print("🚫 Нет партнёров в пайплайне.")
else:
    print(f"{'Партнёр':<20} {'Статус':<22} {'Приоритет':<10} {'След. шаг'}")
    print("-" * 80)
    for f in sorted(files):
        with open(f, 'r') as fh:
            data = json.load(fh)
        company = data.get("company", "?")
        status = data.get("status", "?")
        priority = data.get("priority", "?")
        next_action = data.get("next_action", "?")
        print(f"{company:<20} {status:<22} {priority:<10} {next_action}")

    # Сводка
    print("\n--- СВОДКА ---")
    statuses = {}
    for f in files:
        with open(f, 'r') as fh:
            d = json.load(fh)
        st = d.get("status", "unknown")
        statuses[st] = statuses.get(st, 0) + 1
    for st, cnt in statuses.items():
        print(f"{st}: {cnt}")
