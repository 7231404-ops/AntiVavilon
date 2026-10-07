#!/usr/bin/env python3
import sys
import os

BASE_DIR = os.path.expanduser("~/AntiVavilon")
sys.path.append(BASE_DIR)
import a18_heuristic_engine as engine

raw_event = {
    "locomotive_id": "ТЭМ2-412",
    "section": "Маневровый парк ст. Костанай",
    "duration_minutes": 180,
    "oil_pressure_bar": 2.4,
    "coolant_temp_c": 68
}

fact = engine.analyze_raw_event("WARMUP_TELEMETRY", raw_event)
if fact:
    fact_id = fact.get("id")
    fact_hash = fact.get("hash", "")[:16]
    print(f"✅ Обнаружена аномалия! Создан доказанный факт: {fact_id}")
    print(f"Хэш блока: {fact_hash}...")
else:
    print("Отклонений от регламента не выявлено.")
