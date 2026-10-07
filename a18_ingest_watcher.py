#!/usr/bin/env python3
import os
import csv
import shutil
import a18_heuristic_engine as engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INCOMING_DIR = os.path.join(BASE_DIR, "incoming")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed")
os.makedirs(INCOMING_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

def scan_incoming():
    if not os.path.exists(INCOMING_DIR):
        return
    for fname in os.listdir(INCOMING_DIR):
        fpath = os.path.join(INCOMING_DIR, fname)
        if not os.path.isfile(fpath):
            continue
        print(f"Обнаружен входной файл телеметрии: {fname}")
        if fname.endswith(".csv"):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        evt_type = row.get("type", "").strip()
                        if evt_type == "WARMUP_TELEMETRY":
                            engine.analyze_raw_event(evt_type, {
                                "locomotive_id": row.get("loco", "Н/Д"),
                                "duration_minutes": float(row.get("duration", 0)),
                                "section": row.get("section", "Депо ТЧ-20")
                            })
                        elif evt_type == "FUEL_DROP":
                            engine.analyze_raw_event(evt_type, {
                                "locomotive_id": row.get("loco", "Н/Д"),
                                "volume_liters": float(row.get("liters", 0)),
                                "section": row.get("section", "Парк экипировки")
                            })
                        elif evt_type == "SHIFT_REPORT":
                            engine.analyze_raw_event(evt_type, {
                                "brigade_id": row.get("brigade", "Н/Д"),
                                "reported_hours": float(row.get("reported", 0)),
                                "telemetry_hours": float(row.get("telemetry", 0))
                            })
                print(f"Файл {fname} успешно обработан.")
            except Exception as e:
                print(f"Ошибка парсинга {fname}: {e}")
        shutil.move(fpath, os.path.join(PROCESSED_DIR, fname))

if __name__ == "__main__":
    scan_incoming()
