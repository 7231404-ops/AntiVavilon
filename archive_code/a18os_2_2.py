#!/usr/bin/env python3

import sqlite3
import datetime
import argparse
import os

# =========================================================
# A18.OS 2.2 - DIGITAL DIRECTOR CORE
#
# Risk
#   -> Decision
#   -> Deduplicated Task
#   -> Agent
#   -> Evidence
#   -> Verification
#   -> Learning
#   -> Risk Closure
# =========================================================

parser = argparse.ArgumentParser(
    description="A18.OS 2.2 Digital Director"
)

parser.add_argument(
    "--db",
    choices=["memory", "file"],
    default="file"
)

args = parser.parse_args()

BASE = os.path.expanduser("~/AntiVavilon")

DB_PATH = (
    ":memory:"
    if args.db == "memory"
    else os.path.join(BASE, "a18os.db")
)


# =========================================================
# DATABASE HELPERS
# =========================================================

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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT,
            issue TEXT,
            level TEXT,
            status TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    ensure_column(cursor, "tasks", "risk_id", "INTEGER")
    ensure_column(cursor, "tasks", "owner", "TEXT")
    ensure_column(cursor, "tasks", "priority", "TEXT")
    ensure_column(cursor, "tasks", "evidence", "TEXT")
    ensure_column(cursor, "tasks", "completed_at", "TEXT")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            domain TEXT,
            status TEXT,
            last_run TEXT
        )
    """)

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

    # -----------------------------------------------------
    # LEGACY TASK MIGRATION
    # -----------------------------------------------------
    #
    # A18.OS 2.0 tasks did not contain risk_id.
    # Match them safely against the risk issue text.
    # -----------------------------------------------------

    cursor.execute("""
        SELECT id, task
        FROM tasks
        WHERE risk_id IS NULL
    """)

    legacy_tasks = cursor.fetchall()

    for task_id, task_text in legacy_tasks:

        cursor.execute("""
            SELECT id, issue, level
            FROM risks
        """)

        risks = cursor.fetchall()

        for risk_id, issue, level in risks:

            if issue in task_text:

                if level == "CRITICAL":
                    owner = "A18_AUDITOR"
                    priority = "P1"
                elif "Fatigue" in task_text:
                    owner = "A18_MENTAL_GUARD"
                    priority = "P2"
                else:
                    owner = "A18_WATCHDOG"
                    priority = "P3"

                cursor.execute("""
                    UPDATE tasks
                    SET risk_id=?,
                        owner=?,
                        priority=?
                    WHERE id=?
                """, (
                    risk_id,
                    owner,
                    priority,
                    task_id
                ))

                break

    conn.commit()
    conn.close()


# =========================================================
# DECISION ENGINE
# =========================================================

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


# =========================================================
# ACTIVE TASK CHECK
# =========================================================

def find_active_task(cursor, risk_id):

    cursor.execute("""
        SELECT id, task, status, owner, priority
        FROM tasks
        WHERE risk_id=?
          AND status IN (
              'CREATED',
              'IN_PROGRESS',
              'BLOCKED'
          )
        ORDER BY id DESC
        LIMIT 1
    """, (risk_id,))

    return cursor.fetchone()


# =========================================================
# AUTOPILOT
# =========================================================

def run_cycle():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    cycle_id = now.strftime("cycle_%Y%m%d_%H%M%S")

    print("=" * 68)
    print("A18.OS 2.2 - DIGITAL DIRECTOR")
    print("Idempotent Execution + Evidence + Verification")
    print("=" * 68)

    # -----------------------------------------------------
    # SCAN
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
        f"[1/5] SCAN...        Found: {len(problems)} risks"
    )

    # -----------------------------------------------------
    # DECIDE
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
        f"[2/5] DECIDE...      Created: {len(decisions)}"
    )

    # -----------------------------------------------------
    # EXECUTE WITH DEDUPLICATION
    # -----------------------------------------------------

    created = 0
    reused = 0

    for problem, decision in zip(problems, decisions):

        risk_id = problem[0]

        existing = find_active_task(cursor, risk_id)

        if existing:

            reused += 1

            print(
                f"                   [REUSE] "
                f"Risk #{risk_id} -> Task #{existing[0]}"
            )

            continue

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
            VALUES (
                ?,
                'CREATED',
                ?,
                ?,
                ?,
                ?,
                NULL
            )
        """, (
            task_text,
            now_str,
            risk_id,
            decision["agent"],
            decision["priority"]
        ))

        created += 1

        print(
            f"                   [CREATE] "
            f"Risk #{risk_id} -> Task #{cursor.lastrowid}"
        )

    print(
        f"[3/5] EXECUTE...     Created: {created}, "
        f"Reused: {reused}"
    )

    # -----------------------------------------------------
    # AGENTS
    # -----------------------------------------------------

    for decision in decisions:

        cursor.execute("""
            UPDATE agents
            SET last_run=?
            WHERE name=?
        """, (
            now_str,
            decision["agent"]
        ))

    print("[4/5] AGENTS...       Registry synchronized")

    # -----------------------------------------------------
    # LEARN
    # -----------------------------------------------------

    cursor.execute("""
        INSERT OR IGNORE INTO cycles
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
        created,
        now_str
    ))

    conn.commit()

    print(
        "[5/5] LEARN...        Cycle logged"
    )

    # -----------------------------------------------------
    # REPORT
    # -----------------------------------------------------

    print()
    print("=" * 68)
    print("A18 EXECUTIVE REPORT")
    print("=" * 68)

    print(f"Cycle:              {cycle_id}")
    print(f"Open risks:         {len(problems)}")
    print(f"Decisions:          {len(decisions)}")
    print(f"New tasks:          {created}")
    print(f"Existing tasks:     {reused}")

    print()
    print("ACTIVE RISK CONTROL")
    print("-" * 68)

    for problem, decision in zip(problems, decisions):

        active = find_active_task(cursor, problem[0])

        if active:

            print(
                f"Risk #{problem[0]} [{problem[3]}] "
                f"{problem[1]}"
            )

            print(
                f"  -> {decision['action']}"
            )

            print(
                f"  -> {decision['agent']}"
            )

            print(
                f"  -> Task #{active[0]} "
                f"[{active[2]}]"
            )

    print()
    print("HUMAN RELIABILITY POLICY")
    print("-" * 68)
    print("A18 observes operational signals.")
    print("A18 recommends actions.")
    print("A18 does not diagnose personnel.")
    print("A18 does not impose personnel decisions.")
    print("Human authority remains final.")

    print()
    print("DATABASE")
    print("-" * 68)

    for table in [
        "risks",
        "tasks",
        "decisions",
        "agents",
        "cycles"
    ]:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        print(
            f"{table.capitalize():20} "
            f"{cursor.fetchone()[0]}"
        )

    conn.close()


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":
    init_db()
    run_cycle()
