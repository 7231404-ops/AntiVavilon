import sqlite3
import json
import hashlib
import os
from datetime import datetime

DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/a18os_docflow.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Таблица цифровых журналов (взамен бумажных)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS digital_journals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        journal_type TEXT NOT NULL,          -- 'TO-1', 'TO-2', 'KIP', 'MED_CHECK', 'GSM_BALANCE'
        object_id TEXT NOT NULL,             -- Номер локомотива (напр. ЧМЭ3-5269) или ФИО
        inspector_id TEXT NOT NULL,          -- Кто проверил / оформил
        status TEXT NOT NULL,                -- 'APPROVED', 'REJECTED', 'WARNING'
        details TEXT,                        -- JSON с параметрами (давление, песок, ветошь)
        hash_sha256 TEXT NOT NULL,           -- Цифровой слепок для ревизоров
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 2. Таблица автоматических приказов и предписаний
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS auto_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE,
        trigger_reason TEXT NOT NULL,        -- Напр: 'Просрочка ТО-2 > 144ч'
        target_person TEXT NOT NULL,         -- Ответственное лицо
        action_required TEXT NOT NULL,       -- Требуемое действие
        status TEXT DEFAULT 'PENDING',       -- 'PENDING', 'EXECUTED', 'CANCELLED'
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 3. Функция записи в журнал
    def log_to_journal(journal_type, object_id, inspector, status, details_dict):
        details_str = json.dumps(details_dict, ensure_ascii=False)
        timestamp = datetime.now().isoformat()
        raw_data = f"{journal_type}|{object_id}|{inspector}|{status}|{details_str}|{timestamp}"
        doc_hash = hashlib.sha256(raw_data.encode('utf-8')).hexdigest()

        cursor.execute('''
        INSERT INTO digital_journals (journal_type, object_id, inspector_id, status, details, hash_sha256)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (journal_type, object_id, inspector, status, details_str, doc_hash))
        conn.commit()
        return doc_hash

    # Фиксируем контрольные проверки из реальных протоколов КТЖ
    h1 = log_to_journal('TO-2_CONTROL', 'ЧМЭ3-5269', 'Ревизор Саурбаев Р.С.', 'REJECTED', {
        'violation': 'Просрочка ТО-2 на 144 часа',
        'action': 'Отцепка от поезда, направление в ПТОЛ Тобол',
        'normative': 'Приказ № 160 от 07.08.2026г.'
    })

    h2 = log_to_journal('KIP_TRACKER', 'Машинист Енсепов И.', 'Система A18.OS', 'WARNING', {
        'violation': 'Просрочка КИП более 1 года',
        'action': 'Блокировка назначения в наряд без инструктора',
        'normative': 'Протокол Токбергенова Е.А. от 11.08.2026г.'
    })

    conn.close()

    print("✅ [A18 DOCFLOW] База цифрового документооборота успешно развернута!")
    print(f"🔑 Запись ТО-2 запечатана SHA-256: {h1[:16]}...")
    print(f"🔑 Запись КИП запечатана SHA-256: {h2[:16]}...")

if __name__ == "__main__":
    init_db()
