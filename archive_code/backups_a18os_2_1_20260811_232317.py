#!/usr/bin/env python3

import sqlite3
import datetime
import argparse
import json
import os

# ---------------------------------------------------------
# A18.OS 2.1 - DIGITAL DIRECTOR CORE
# Risk -> Decision -> Task -> Agent -> Evidence -> Learning
# ---------------------------------------------------------

parser = argparse.ArgumentParser(
    description="A18.OS 2.1 Digital Director"
)
parser.add_argument(
    "--db",
    choices=["memory", "file"],
    default="file",
    help="Database mode"
)
args = parser.parse_args()

BASE = os.path.expanduser("~/AntiVavilon")

DB_PATH = (
    ":memory:"
    if args.db == "memory"
    else os.path.join(BASE, "a18os.db")
)


# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------

def column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    return column in [row[1] for row in cursor.fetchall()]


def ensure_column(cursor, table, column, definition):
    if not column_exists(cursor, table, column):
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Risks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT,
            issue TEXT,
            level TEXT,
            status TEXT
        )
    """)

    # Tasks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    # Safe schema evolution
    ensure_column(cursor, "tasks", "risk_id", "INTEGER")
    ensure_column(cursor, "tasks", "owner", "TEXT")
    ensure_column(cursor, "tasks", "priority", "TEXT")
    ensure_column(cursor, "tasks", "evidence", "TEXT")
    ensure_column(cursor, "tasks", "completed_at", "TEXT")

    # Agents
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            domain TEXT,
            status TEXT,
            last_run TEXT
        )
    """)

    # Decisions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_id INTEGER,
            action TEXT,
            agent TEXT,
            priority TEXT,
            created_at TEXT
        )
    """)

    # Cycles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cycles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cycle_id TEXT UNIQUE,
            risks_found INTEGER,
            decisions_created INTEGER,
            tasks_created INTEGER,
            timestamp TEXT
        )
    """)

    # Seed risks only when database is empty
    cursor.execute("SELECT COUNT(*) FROM risks")

    if cursor.fetchone()[0] == 0:
        seed = [
            (
                "Document Control",
                "Manual approval loses documents",
                "CRITICAL",
                "OPEN"
            ),
            (
                "Fatigue Guard",
                "Compressed rest intervals in shift 2",
                "HIGH",
                "OPEN"
            ),
            (
                "Broadcasting",
                "QC buffer validation warning",
                "MEDIUM",
                "OPEN"
            ),
        ]

        cursor.executemany("""
            INSERT INTO risks
            (domain, issue, level, status)
            VALUES (?, ?, ?, ?)
        """, seed)

    # Agent registry
    agents = [
        ("A18_AUDITOR", "COMPLIANCE", "READY"),
        ("A18_MENTAL_GUARD", "HUMAN_RELIABILITY", "READY"),
        ("A18_WATCHDOG", "OPERATIONS", "READY"),
        ("A18_FINANCE", "FINANCE", "READY"),
    ]

    for name, domain, status in agents:
        cursor.execute("""
            INSERT OR IGNORE INTO agents
            (name, domain, status)
            VALUES (?, ?, ?)
        """, (name, domain, status))

    conn.commit()
    conn.close()


# ---------------------------------------------------------
# DECISION ENGINE
# ---------------------------------------------------------

def make_decision(problem):
    risk_id = problem[0]
    domain = problem[1]
    level = problem[3]

    if level == "CRITICAL":
        return {
            "risk_id": risk_id,
            "action": "IMMEDIATE_REVIEW",
            "agent": "A18_AUDITOR",
            "priority": "P1"
        }

    if domain == "Fatigue Guard":
        return {
            "risk_id": risk_id,
            "action": "CHECK_HUMAN_FACTOR",
            "agent": "A18_MENTAL_GUARD",
            "priority": "P2"
        }

    return {
        "risk_id": risk_id,
        "action": "MONITOR",
        "agent": "A18_WATCHDOG",
        "priority": "P3"
    }


# ---------------------------------------------------------
# AUTOPILOT CYCLE
# ---------------------------------------------------------

def run_autopilot_cycle():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    cycle_id = now.strftime("cycle_%Y%m%d_%H%M%S")

    print("=" * 64)
    print("A18.OS 2.1 - DIGITAL DIRECTOR")
    print("Risk -> Decision -> Task -> Agent -> Evidence -> Learning")
    print("=" * 64)

    print(
        f"[OK] Database ready "
        f"({'In-Memory' if args.db == 'memory' else 'File DB'})"
    )

    print()
    print("=" * 64)
    print(f"AUTOPILOT CYCLE: {cycle_id}")
    print("=" * 64)

    # -----------------------------------------------------
    # 1. SCAN
    # -----------------------------------------------------

    cursor.execute("""
        SELECT *
        FROM risks
        WHERE status='OPEN'
        ORDER BY
            CASE level
                WHEN 'CRITICAL' THEN 1
                WHEN 'HIGH' THEN 2
                WHEN 'MEDIUM' THEN 3
                ELSE 4
            END
    """)

    problems = cursor.fetchall()

    print(
        f"[1/5] SCAN...      Found: {len(problems)} problems"
    )

    # -----------------------------------------------------
    # 2. DECIDE
    # -----------------------------------------------------

    decisions = []

    for problem in problems:

        decision = make_decision(problem)
        decisions.append(decision)

        cursor.execute("""
            INSERT INTO decisions
            (risk_id, action, agent, priority, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            decision["risk_id"],
            decision["action"],
            decision["agent"],
            decision["priority"],
            now_str
        ))

    print(
        f"[2/5] DECIDE...    Created: {len(decisions)} decisions"
    )

    # -----------------------------------------------------
    # 3. EXECUTE
    # -----------------------------------------------------

    for problem, decision in zip(problems, decisions):

        task_text = (
            f"{decision['action']}: "
            f"{problem[2]}"
        )

        cursor.execute("""
            INSERT INTO tasks
            (
                task,
                status,
                created_at,
                risk_id,
                owner,
                priority,
                evidence
            )
            VALUES (?, 'CREATED', ?, ?, ?, ?, NULL)
        """, (
            task_text,
            now_str,
            problem[0],
            decision["agent"],
            decision["priority"]
        ))

    tasks_created = len(decisions)

    print(
        f"[3/5] EXECUTE...   Created: {tasks_created} tasks"
    )

    # -----------------------------------------------------
    # 4. AGENTS
    # -----------------------------------------------------

    for decision in decisions:

        agent = decision["agent"]

        cursor.execute("""
            UPDATE agents
            SET last_run=?
            WHERE name=?
        """, (now_str, agent))

    print("[4/5] AGENTS...")

    cursor.execute("""
        SELECT name, domain, status
        FROM agents
        ORDER BY name
    """)

    for name, domain, status in cursor.fetchall():
        print(
            f"                   [{name}] "
            f"{domain}: {status}"
        )

    # -----------------------------------------------------
    # 5. LEARN
    # -----------------------------------------------------

    cursor.execute("""
        INSERT INTO cycles
        (
            cycle_id,
            risks_found,
            decisions_created,
            tasks_created,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        cycle_id,
        len(problems),
        len(decisions),
        tasks_created,
        now_str
    ))

    conn.commit()

    print(
        "[5/5] LEARN...     Cycle logged"
    )

    # -----------------------------------------------------
    # EXECUTIVE REPORT
    # -----------------------------------------------------

    critical = sum(
        1 for p in problems if p[3] == "CRITICAL"
    )

    high = sum(
        1 for p in problems if p[3] == "HIGH"
    )

    medium = sum(
        1 for p in problems if p[3] == "MEDIUM"
    )

    print()
    print("=" * 64)
    print("A18 EXECUTIVE REPORT")
    print("=" * 64)

    print(f"Cycle:              {cycle_id}")
    print(f"Risks detected:     {len(problems)}")
    print(f"Decisions:          {len(decisions)}")
    print(f"Tasks created:      {tasks_created}")
    print(f"Critical:           {critical}")
    print(f"High:               {high}")
    print(f"Medium:             {medium}")

    print()
    print("RISK -> DECISION -> AGENT")
    print("-" * 64)

    for problem, decision in zip(problems, decisions):

        print(
            f"[{problem[3]}] "
            f"{problem[1]} :: "
            f"{decision['action']} -> "
            f"{decision['agent']} "
            f"({decision['priority']})"
        )

    print()
    print("CRITICAL RISKS")
    print("-" * 64)

    for problem in problems:

        if problem[3] == "CRITICAL":
            print(f"! {problem[2]}")

    print()
    print("HUMAN RELIABILITY")
    print("-" * 64)

    fatigue = [
        p for p in problems
        if p[1] == "Fatigue Guard"
    ]

    if fatigue:
        print(
            "[!] Fatigue Guard signal detected."
        )
        print(
            "    A18_MENTAL_GUARD assigned for review."
        )
        print(
            "    No automated decision imposed on personnel."
        )
    else:
        print("No active fatigue signal.")

    print()
    print("DATABASE")
    print("-" * 64)

    cursor.execute("SELECT COUNT(*) FROM risks")
    print(f"Risks:              {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM tasks")
    print(f"Tasks:              {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM decisions")
    print(f"Decisions:          {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM cycles")
    print(f"Cycles:             {cursor.fetchone()[0]}")

    conn.close()


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

if __name__ == "__main__":
    init_db()
    run_autopilot_cycle()
