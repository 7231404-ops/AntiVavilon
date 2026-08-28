#!/usr/bin/env python3
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "a18_audit_log.db"

def get_stats():
    if not DB_PATH.exists():
        print("⚠️ База данных аудита пока пуста.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM audit_logs")
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT verdict, COUNT(*) FROM audit_logs GROUP BY verdict")
    verdicts = dict(cursor.fetchall())
    
    cursor.execute("SELECT matched_rule, COUNT(*) FROM audit_logs WHERE matched_rule IS NOT NULL GROUP BY matched_rule")
    rules = dict(cursor.fetchall())
    
    conn.close()
    
    print("=" * 65)
    print("        A18.SYSTEMS — СТАТИСТИКА И МЕТРИКИ ОРАКУЛА        ")
    print("=" * 65)
    print(f"📈 Всего проверено запросов: {total}")
    print("\n📊 Распределение вердиктов:")
    for v, count in verdicts.items():
        pct = (count / total * 100) if total > 0 else 0
        print(f"  • {v:<15}: {count:<4} ({pct:.1f}%)")
        
    print("\n🛡️ Сработавшие правила (Top Rules):")
    if rules:
        for r, count in rules.items():
            print(f"  • {r:<20}: {count} раз(а)")
    else:
        print("  • Нет зафиксированных срабатываний")
    print("=" * 65)

if __name__ == "__main__":
    get_stats()
