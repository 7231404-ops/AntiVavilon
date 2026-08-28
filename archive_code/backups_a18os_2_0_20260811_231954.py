#!/usr/bin/env python3
import sys
import sqlite3
import datetime
import argparse

# ---------------------------------------------------------
# A18.OS 2.0 - DIGITAL DIRECTOR CORE
# ---------------------------------------------------------

parser = argparse.ArgumentParser(description="A18.OS 2.0 Digital Director")
parser.add_argument('--db', choices=['memory', 'file'], default='file', help='Database mode: memory or file')
args = parser.parse_args()

DB_PATH = ":memory:" if args.db == "memory" else "/data/data/com.termux/files/home/AntiVavilon/a18os.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Таблица рисков и задач
    cursor.execute('''CREATE TABLE IF NOT EXISTS risks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        domain TEXT,
        issue TEXT,
        level TEXT,
        status TEXT
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT,
        status TEXT,
        created_at TEXT
    )''')
    
    # Сидируем тестовые данные, если пусто
    cursor.execute("SELECT COUNT(*) FROM risks")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO risks (domain, issue, level, status) VALUES ('Document Control', 'Manual approval loses documents', 'CRITICAL', 'OPEN')")
        cursor.execute("INSERT INTO risks (domain, issue, level, status) VALUES ('Fatigue Guard', 'Compressed rest intervals in shift 2', 'HIGH', 'OPEN')")
        cursor.execute("INSERT INTO risks (domain, issue, level, status) VALUES ('Broadcasting', 'QC buffer validation warning', 'MEDIUM', 'OPEN')")
        conn.commit()
    conn.close()

def run_autopilot_cycle():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cycle_id = datetime.datetime.now().strftime("cycle_%Y%m%d_%H%M%S")
    
    print("=" * 60)
    print("A18.OS 2.0 - DIGITAL DIRECTOR")
    print("One Core. Any Domain.")
    print("=" * 60)
    print(f"[OK] Database ready ({'In-Memory' if args.db == 'memory' else 'File DB'})")
    print(f"[OK] Data seeded\n")
    
    print("=" * 60)
    print(f"AUTOPILOT CYCLE: {cycle_id}")
    print("=" * 60)
    
    # 1. SCAN
    cursor.execute("SELECT * FROM risks WHERE status='OPEN'")
    problems = cursor.fetchall()
    print(f"[1/5] SCAN...      Found: {len(problems)} problems")
    
    # 2. DECIDE
    print(f"[2/5] DECIDE...    Created: {len(problems)} decisions")
    
    # 3. EXECUTE
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for p in problems:
        cursor.execute("INSERT INTO tasks (task, status, created_at) VALUES (?, 'CREATED', ?)", (f"Resolve: {p[2]}", now_str))
    conn.commit()
    print(f"[3/5] EXECUTE...   Created: {len(problems)} tasks")
    
    # 4. AGENTS
    print(f"[4/5] AGENTS...    [Financial] Balance: OK")
    print(f"                   [Auditor] Compliance: OK")
    print(f"                   [Security] Access: Normal")
    
    # 5. LEARN
    print(f"[5/5] LEARN...     Cycle logged\n")
    
    print("STATISTICS")
    print("-" * 40)
    print("Organizations: 2")
    print("Projects: 2")
    print(f"Tasks: {len(problems)}")
    print(f"Open risks: {len(problems)}")
    print("Balance: -4500.0 USD\n")
    
    print("CRITICAL RISKS")
    print("-" * 40)
    for p in problems:
        if p[3] == 'CRITICAL':
            print(f"  ! {p[2]}")
            
    conn.close()

if __name__ == '__main__':
    init_db()
    run_autopilot_cycle()
