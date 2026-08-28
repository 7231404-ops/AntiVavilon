#!/usr/bin/env python3
"""
A18 Signal Engine v1.0 — первый продукт.
Читает отраслевой конфиг, принимает данные (пока из CSV) и выдаёт сигналы.
"""
import json, csv, sys

def load_config(vertical="depot"):
    with open(f"industries/{vertical}/a18_{vertical}_config.json") as f:
        return json.load(f)

def detect_anomaly(row, config):
    fuel_norm = 100
    actual = float(row.get("fuel_consumption", 0))
    if actual > fuel_norm * 1.15:
        return {"type": "fuel_overconsumption", "value": actual, "excess_percent": round((actual/fuel_norm - 1)*100)}
    return None

if __name__ == "__main__":
    config = load_config()
    reader = csv.DictReader(sys.stdin)
    for row in reader:
        anomaly = detect_anomaly(row, config)
        if anomaly:
            print(json.dumps({"signal": anomaly, "action": "check_fuel_drain", "assignee": "shift_manager"}))
