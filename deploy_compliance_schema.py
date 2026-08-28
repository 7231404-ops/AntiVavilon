#!/usr/bin/env python3
import sqlite3
import os

DB_PATH = "data/mustang_depot.db"

SCHEMA_COMPLIANCE = """
-- 1. Таблица единых нарушений и рисков (Findings)
CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    finding_code TEXT UNIQUE,
    domain TEXT NOT NULL,               -- 'PROMBEZ', 'FIRE', 'ECOLOGY', 'TRAIN_SAFETY', 'HSE'
    object_name TEXT NOT NULL,
    normative_ref TEXT NOT NULL,
    violation_fact TEXT NOT NULL,
    risk_level TEXT NOT NULL,           -- 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'
    inspector_id TEXT NOT NULL,
    responsible_person TEXT NOT NULL,
    deadline DATE NOT NULL,
    status TEXT DEFAULT 'OPEN',         -- 'OPEN', 'IN_PROGRESS', 'VERIFIED', 'CLOSED'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Таблица доказательной базы (Evidence Chain)
CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    finding_id INTEGER NOT NULL,
    evidence_type TEXT NOT NULL,        -- 'PHOTO', 'ACT_PDF', 'MEASUREMENT', 'LOG'
    file_path TEXT,
    sha256_hash TEXT NOT NULL,          -- SHA-256 слепок первичного документа
    imported_by TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(finding_id) REFERENCES findings(id)
);

-- 3. Таблица корректирующих действий (Corrective Actions)
CREATE TABLE IF NOT EXISTS corrective_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    finding_id INTEGER NOT NULL,
    action_taken TEXT NOT NULL,
    performed_by TEXT NOT NULL,
    reinspection_date DATE,
    reinspection_result TEXT,           -- 'PASSED', 'FAILED'
    verified_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(finding_id) REFERENCES findings(id)
);

-- 4. Контур Безопасности Движения и КИП (Train Safety)
CREATE TABLE IF NOT EXISTS train_safety (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    personnel_name TEXT NOT NULL,
    locomotive_id TEXT NOT NULL,
    kip_last_date DATE NOT NULL,
    kip_status TEXT NOT NULL,           -- 'VALID', 'EXPIRED', 'WARNING'
    to2_hours_remaining INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Контур Пожарной Безопасности (Fire Safety)
CREATE TABLE IF NOT EXISTS fire_safety (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT NOT NULL,
    equipment_type TEXT NOT NULL,       -- 'EXTINGUISHER', 'HYDRANT', 'ALARM'
    serial_number TEXT,
    expiration_date DATE,
    status TEXT NOT NULL,               -- 'OK', 'EXPIRED', 'FAULTY', 'NO_SEAL'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def apply_migration():
    if not os.path.exists(DB_PATH):
        print(f"❌ База данных {DB_PATH} не найдена!")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.executescript(SCHEMA_COMPLIANCE)
        conn.commit()
        print("✅ [COMPLIANCE ENGINE] Новые таблицы успешно внедрены в mustang_depot.db!")
    except Exception as e:
        print(f"❌ Ошибка миграции: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    apply_migration()
