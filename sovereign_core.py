#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
МОДУЛЬ: Sovereign Core (АнтиВавилон: Контур прямого действия)
ФИЛОСОФСКИЙ БАЗИС:
  1. Ноль ($0$) — это непроявленный потенциал. Он нестабилен.
  2. Единица ($1$) — это зафиксированный факт действия (State Mutation).
  3. Суверенитет — независимость от внешних чужих API и облаков.
  4. Причина преобладает над следствием: система не ждет события, она валидирует реальность.
"""

import os
import sys
import time
import json
import sqlite3
import hashlib
from typing import Dict, Any, Optional

DB_FILE = "antivavilon_node.db"


class SovereignAxiom:
    """
    АКСИОМА 1: ПЕРЕХОД 0 -> 1.
    Мысль/потенциал (state=0) превращается в физический факт (state=1)
    только через фиксацию криптографического следа (хеш действия).
    """

    @staticmethod
    def collapse_wavefunction(intent: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        timestamp = time.time()
        raw_seed = f"{intent}:{json.dumps(payload, sort_keys=True)}:{timestamp}"
        signature = hashlib.sha256(raw_seed.encode("utf-8")).hexdigest()

        return {
            "state": 1,  # Факт состоялся
            "intent": intent,
            "signature": signature,
            "timestamp": timestamp,
            "payload": payload
        }


class AntiBabylonNode:
    """
    АКСИОМА 2: СУВЕРЕННЫЙ ПЕРИМЕТР.
    Никаких внешних платных SDK. Только локальный атомарный SQLite,
    строгая типизация и независимость от сетевых сбоев.
    """

    def __init__(self, db_path: str = DB_FILE):
        self.db_path = db_path
        self._bootstrap_ledger()

    def _bootstrap_ledger(self) -> None:
        """Инициализация книги фактов (Ledger of Actions)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reality_ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    state INTEGER NOT NULL,
                    intent TEXT NOT NULL,
                    signature TEXT UNIQUE NOT NULL,
                    timestamp REAL NOT NULL,
                    payload_json TEXT NOT NULL
                )
            """)
            conn.commit()

    def execute_will(self, intent: str, payload: Dict[str, Any]) -> str:
        """
        АКСИОМА 3: ПРИЧИННОЕ ДЕЙСТВИЕ (Causa).
        Намерение оператора мгновенно прошивается в неизменяемую историю.
        """
        action = SovereignAxiom.collapse_wavefunction(intent, payload)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO reality_ledger (state, intent, signature, timestamp, payload_json)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    action["state"],
                    action["intent"],
                    action["signature"],
                    action["timestamp"],
                    json.dumps(action["payload"], ensure_ascii=False)
                ))
                conn.commit()
            except sqlite3.IntegrityError:
                raise RuntimeError("Нарушение причинности: сигнатура уже существует в ткани реальности.")

        return action["signature"]

    def audit_sovereignty(self) -> Dict[str, Any]:
        """
        АКСИОМА 4: АНТИЭНТРОПИЯ.
        Ревизия узла: сколько порядка создано из хаоса.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), MIN(timestamp), MAX(timestamp) FROM reality_ledger")
            count, first_action, last_action = cursor.fetchone()

        return {
            "node_status": "SOVEREIGN_ONLINE",
            "materialized_actions": count or 0,
            "lifespan_seconds": round((last_action - first_action), 2) if first_action and last_action else 0,
            "entropy_resisted": True
        }


if __name__ == "__main__":
    print("[*] Запуск суверенного узла. Инициализация контура...")
    node = AntiBabylonNode()

    test_intent = "RECORD_TRANSACTION"
    test_data = {
        "operator": "Сергей Петрович",
        "action": "Фиксация суверенного статуса узла",
        "budget_kzt": 0,
        "external_deps": False
    }

    sig = node.execute_will(test_intent, test_data)
    print(f"[+] Действие материализовано в SQLite. Хеш-слепок: {sig[:16]}...")

    audit = node.audit_sovereignty()
    print(f"[+] Состояние узла: {json.dumps(audit, indent=2, ensure_ascii=False)}")
