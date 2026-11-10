#!/usr/bin/env python3
import json
import os
from datetime import datetime

MEMORY_DIR = os.path.expanduser("~/AntiVavilon/memory")
LOG_FILE = os.path.join(MEMORY_DIR, "ephemeral", "events.log")
RULES_FILE = os.path.join(MEMORY_DIR, "rules", "learned_rules.md")
STATE_FILE = os.path.join(MEMORY_DIR, "state", "node_state.json")

def dream():
    print(f"[*] Запуск цикла dreaming: {datetime.now().isoformat()}")
    
    if not os.path.exists(LOG_FILE):
        print("[-] Событий за день нет. Завершение сна.")
        return

    # 1. Чтение сырых логов
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        events = [line.strip() for line in f if line.strip()]

    # 2. Анализ сбоев и паттернов
    errors = [e for e in events if "ERROR" in e or "FAIL" in e]
    successes = [e for e in events if "SUCCESS" in e or "OK" in e]

    # 3. Кристаллизация знаний (Dreaming synthesis)
    summary = {
        "last_consolidation": datetime.now().isoformat(),
        "total_operations": len(events),
        "success_rate": round(len(successes) / len(events) * 100, 2) if events else 100,
        "unresolved_errors": len(errors)
    }

    # Обновление постоянного состояния
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    # 4. Очистка временного буфера (стирание дневного шума)
    open(LOG_FILE, "w").close()
    print(f"[+] Фаза сна завершена. Синтезировано операций: {len(events)}. Мусор удален.")

if __name__ == "__main__":
    dream()
