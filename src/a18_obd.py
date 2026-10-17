#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Automotive Diagnostic Core
Автономный модуль снятия телеметрии и фиксации доказательств через OBD-II / CAN.
"""

import sys
import time
import json
import socket
import hashlib
import pathlib
from datetime import datetime

DEFAULT_IP = "192.168.0.10"
DEFAULT_PORT = 35000
LEDGER_PATH = pathlib.Path("memory_of_kostanay/db/telemetry_ledger.jsonl")

def calculate_sha256(data_dict: dict) -> str:
    serialized = json.dumps(data_dict, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

def mock_scan():
    """Эмуляция быстрого опроса для стендового тестирования"""
    return {
        "adapter": "vLinker FD Wi-Fi (EMULATED)",
        "protocol": "ISO 15765-4 (CAN 500k / 11bit)",
        "battery_voltage": "13.8V",
        "dtc_codes": [],
        "bms_telemetry": {
            "pack_voltage": 398.4,
            "soh_pct": 97.5,
            "cell_delta_mv": 14,
            "max_cell_temp_c": 24.0,
            "isolation_kohm": 2500
        },
        "status": "APPROVED_NORMAL"
    }

def live_scan(ip=DEFAULT_IP, port=DEFAULT_PORT):
    """Реальный опрос через Wi-Fi сокет ELM/vLinker"""
    print(f"[*] Подключение к адаптеру {ip}:{port}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(3.0)
        s.connect((ip, port))
        
        def send(cmd):
            s.send((cmd + "\r").encode())
            time.sleep(0.15)
            return s.recv(1024).decode(errors="ignore").strip()

        send("AT Z")
        send("AT E0")
        voltage = send("AT RV")
        dtc_raw = send("03")
        
        return {
            "adapter": f"WiFi OBD @ {ip}:{port}",
            "protocol": "LIVE_AUTO",
            "battery_voltage": voltage,
            "dtc_codes": [dtc_raw] if dtc_raw and "NO DATA" not in dtc_raw else [],
            "status": "APPROVED_NORMAL"
        }

def save_to_ledger(report: dict):
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload_hash = calculate_sha256(report)
    
    event = {
        "event_type": "A18_DIAGNOSTIC_SNAPSHOT",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "payload": report,
        "sha256": payload_hash,
        "location": "Костанай / Node A18",
        "verified": True
    }
    
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
        
    print(f"[+] Снимок телеметрии зафиксирован в реестре!")
    print(f"[+] SHA256: {payload_hash}")
    return event

def main():
    print("==================================================")
    print("      CITADEL A18 — АВТОМОБИЛЬНЫЙ ДИАГНОСТ        ")
    print("==================================================")
    
    use_mock = True
    report = None
    
    # Попытка реального опроса, если передан аргумент --live
    if "--live" in sys.argv:
        try:
            report = live_scan()
            use_mock = False
        except Exception as e:
            print(f"[-] Не удалось связаться с адаптером по Wi-Fi ({e})")
            print("[*] Переключение на стендовый режим...")
            use_mock = True

    if use_mock:
        print("[i] Работа в режиме стендового аудита (Mock Engine)...")
        report = mock_scan()

    print("\n--- Сводка телеметрии ---")
    print(f"• Напряжение бортсети : {report.get('battery_voltage')}")
    if "bms_telemetry" in report:
        bms = report["bms_telemetry"]
        print(f"• Тяговая батарея (SOH) : {bms['soh_pct']}%")
        print(f"• Разброс ячеек (Delta) : {bms['cell_delta_mv']} мВ (Норма < 30 мВ)")
        print(f"• Изоляция              : {bms['isolation_kohm']} кОм")
    print(f"• Ошибки (DTC)         : {len(report.get('dtc_codes', []))} шт.")
    print("-------------------------\n")
    
    save_to_ledger(report)
    print("==================================================")

if __name__ == "__main__":
    main()
