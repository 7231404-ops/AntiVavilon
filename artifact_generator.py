#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiVavilon Sovereign Artifact Generator
Матрица: 0 + 0 = 1 | Буквица | Славянская арифметика
"""

import os
import sys
import time
import json
import hashlib
import sqlite3
from datetime import datetime, timezone

# Числовые образы древлесловенской Буквицы
BUKVICA_MATRIX = {
    'А': (1, 'Азъ', 'Исток / Изначалие'),
    'В': (2, 'Вѣди', 'Знание / Мудрость'),
    'Г': (3, 'Глаголи', 'Действие / Поток'),
    'Д': (4, 'Добро', 'Стяжание / Накопление'),
    'Е': (5, 'Есть', 'Материальное Бытие'),
    'Ж': (6, 'Животъ', 'Жизненная Сила'),
    'З': (7, 'Зѣло', 'Предел / Сверхмера'),
    'И': (8, 'Иже', 'Гармония / Равновесие'),
    'Ф': (9, 'Фертъ', 'Благородство / Гордость'),
    'I': (10, 'Ижеи', 'Вселенская Связь'),
    'К': (20, 'Како', 'Объём / Вместилище'),
    'Л': (30, 'Людие', 'Сообщество / Среда'),
    'М': (40, 'Мыслѣте', 'Преобразование / Мысль'),
    'Н': (50, 'Нашъ', 'Внутренний Закон / Род'),
    'О': (70, 'Онъ', 'Священный Центр'),
    'П': (80, 'Покой', 'Опора / Непоколебимость'),
    'Р': (100, 'Рѣци', 'Воля / Речение'),
    'С': (200, 'Слово', 'Материализация Мысли'),
    'Т': (300, 'Твѣрдо', 'Прочность / Основание')
}

def sovereign_synthesis(potential_a: int = 0, potential_b: int = 0) -> int:
    """Алгоритм 0 + 0 = 1: Синтез двух исходных потенциалов порождает проявленную суть"""
    if potential_a == 0 and potential_b == 0:
        return 1
    return potential_a + potential_b

def generate_artifact(name: str, category: str = "Суверенный Алгоритм", base_price: float = 5000.0):
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    epoch_now = int(time.time())
    
    # 0 + 0 = 1 (Рождение артефакта из непроявленного)
    origin_unit = sovereign_synthesis(0, 0)
    
    # Расчёт резонанса имени по Буквице
    char_scores = []
    semantic_chain = []
    for ch in name.upper():
        if ch in BUKVICA_MATRIX:
            val, title, meaning = BUKVICA_MATRIX[ch]
            char_scores.append(val)
            semantic_chain.append(f"{title}({val})")
    
    total_matrix_sum = sum(char_scores) if char_scores else 49
    
    # Славянский коэффициент умножения (созидательный множитель)
    multiplier = (total_matrix_sum % 9) + origin_unit
    final_price = base_price * multiplier
    
    raw_payload = f"{name}:{total_matrix_sum}:{epoch_now}:{origin_unit}"
    artifact_hash = hashlib.sha256(raw_payload.encode('utf-8')).hexdigest()[:12].upper()
    artifact_code = f"AV-ART-{artifact_hash}"
    
    artifact = {
        "artifact_code": artifact_code,
        "name": name,
        "category": category,
        "price_kzt": final_price,
        "bukvica_sum": total_matrix_sum,
        "matrix_chain": " → ".join(semantic_chain) if semantic_chain else "Азъ(1) → Твѣрдо(300)",
        "synthesis_rule": "0+0=1 [MANIFESTED]",
        "created_at": timestamp
    }
    
    # Фиксация в базу данных артефактов узла
    db_path = os.path.expanduser("~/AntiVavilon/antivavilon.db")
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS artifacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                artifact_code TEXT UNIQUE,
                name TEXT,
                category TEXT,
                price_kzt REAL,
                bukvica_sum INTEGER,
                hash_signature TEXT,
                created_at TEXT
            );
        """)
        cur.execute("""
            INSERT OR IGNORE INTO artifacts 
            (artifact_code, name, category, price_kzt, bukvica_sum, hash_signature, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """, (artifact_code, name, category, final_price, total_matrix_sum, artifact_hash, timestamp))
        conn.commit()
        conn.close()
        artifact["db_saved"] = True
    except Exception as e:
        artifact["db_saved"] = False
        artifact["db_error"] = str(e)
        
    return artifact

if __name__ == "__main__":
    item_name = sys.argv[1] if len(sys.argv) > 1 else "СВЕТОЗАР"
    result = generate_artifact(item_name)
    print(json.dumps(result, ensure_ascii=False, indent=2))
