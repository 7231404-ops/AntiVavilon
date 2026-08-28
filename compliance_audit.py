#!/usr/bin/env python3
import sqlite3
import os
import json

DB_PATH = "data/mustang_depot.db"

# 12 Обязательных Контуров Compliance OS
REQUIRED_DOMAINS = {
    "1. Промышленная безопасность": ["industrial_safety", "opo_assets", "permits", "equipment_inspections"],
    "2. Пожарная безопасность": ["fire_safety", "extinguishers", "fire_hydrants", "evacuation_routes"],
    "3. Экология и ГСМ": ["environmental", "fuel_writeoffs", "gsm_inventory", "spill_incidents"],
    "4. Электробезопасность": ["electrical_safety", "grounding_checks", "work_permits"],
    "5. Безопасность движения (БД)": ["train_safety", "kip_records", "loco_inspections", "speedometer_tapes"],
    "6. Охрана труда и СИЗ": ["occupational_safety", "ppe_inventory", "personnel_authorizations", "medical_checks"],
    "7. Метео и Утомление (HSE)": ["fatigue_monitoring", "weather_impact", "heat_work_limits"],
    "8. Топливный баланс": ["fuel_finance", "gsm_movements", "storage_tanks"],
    "9. Здания и сооружения": ["building_defects", "ptol_canals", "structural_audits"],
    "10. Аварийная готовность (ЧС)": ["emergency_readiness", "drill_logs", "response_plans"],
    "11. Документы и Предписания": ["findings", "corrective_actions", "official_orders", "acts"],
    "12. Forensic & Audit Trail": ["interface_events", "interface_actions", "audit_events", "evidence"]
}

def audit_compliance_schema():
    print("============================================================")
    print("   A18 SAFETY & COMPLIANCE AUDIT v1 — SCHEMA MATRIX")
    print("============================================================")
    
    if not os.path.exists(DB_PATH):
        print(f"❌ База данных {DB_PATH} не найдена!")
        return

    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cursor = conn.cursor()

    # Получаем список имеющихся таблиц
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    existing_tables = [row[0] for row in cursor.fetchall()]

    print(f"📊 Всего таблиц в БД: {len(existing_tables)}\n")

    domain_status = {}

    for domain, expected_tables in REQUIRED_DOMAINS.items():
        found = [t for t in expected_tables if t in existing_tables]
        missing = [t for t in expected_tables if t not in existing_tables]
        
        if len(found) == len(expected_tables):
            status = "🟢 FULL"
        elif len(found) > 0:
            status = "🟡 PARTIAL"
        else:
            status = "🔴 MISSING"
            
        domain_status[domain] = {
            "status": status,
            "found": found,
            "missing": missing
        }

        print(f"{status} | {domain}")
        print(f"   ├─ Доступно: {found if found else 'Нет'}")
        if missing:
            print(f"   └─ Отсутствует: {missing}")
        print("-" * 60)

    conn.close()

if __name__ == "__main__":
    audit_compliance_schema()
