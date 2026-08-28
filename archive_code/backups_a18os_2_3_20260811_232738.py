#!/usr/bin/env python3

import sqlite3
import datetime
import argparse
import os
import hashlib
import json

# =========================================================
# A18.OS 2.3 - VERIFICATION & EVIDENCE GATE
#
# Risk
#   -> Idempotent Decision
#   -> Idempotent Task
#   -> Agent
#   -> Evidence
#   -> Verification
#   -> Learning
#   -> Risk Closure
#
# SAFETY PRINCIPLE:
# No evidence -> no verification -> no risk closure
# =========================================================

parser = argparse.ArgumentParser(
    description="A18.OS 2.3 Digital Director"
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
# TIME
# =========================================================

def now():

    return datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )


# =========================================================
# DATABASE
# =========================================================

def column_exists(cursor, table, column):

    cursor.execute(
        f"PRAGMA table_info({table})"
    )

    return column in [
        row[1]
        for row in cursor.fetchall()
    ]


def ensure_column(cursor, table, column, definition):

    if not column_exists(
        cursor,
        table,
        column
    ):

        cursor.execute(
            f"""
            ALTER TABLE {table}
            ADD COLUMN {column} {definition}
            """
        )


def init_db():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # -----------------------------------------------------
    # RISKS
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT,
            issue TEXT,
            level TEXT,
            status TEXT
        )
    """)

    # -----------------------------------------------------
    # TASKS
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    ensure_column(
        cursor,
        "tasks",
        "risk_id",
        "INTEGER"
    )

    ensure_column(
        cursor,
        "tasks",
        "owner",
        "TEXT"
    )

    ensure_column(
        cursor,
        "tasks",
        "priority",
        "TEXT"
    )

    ensure_column(
        cursor,
        "tasks",
        "evidence",
        "TEXT"
    )

    ensure_column(
        cursor,
        "tasks",
        "completed_at",
        "TEXT"
    )

    # -----------------------------------------------------
    # AGENTS
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            domain TEXT,
            status TEXT,
            last_run TEXT
        )
    """)

    # -----------------------------------------------------
    # DECISIONS
    # -----------------------------------------------------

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

    # -----------------------------------------------------
    # CYCLES
    # -----------------------------------------------------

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

    # -----------------------------------------------------
    # EVIDENCE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            evidence_type TEXT,
            path TEXT,
            sha256 TEXT,
            description TEXT,
            created_at TEXT,
            created_by TEXT
        )
    """)

    # -----------------------------------------------------
    # VERIFICATIONS
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS verifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            evidence_id INTEGER,
            result TEXT,
            verifier TEXT,
            comment TEXT,
            created_at TEXT
        )
    """)

    # -----------------------------------------------------
    # TASK EVENTS
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS task_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            event TEXT,
            actor TEXT,
            details TEXT,
            created_at TEXT
        )
    """)

    # -----------------------------------------------------
    # AGENT REGISTRY
    # -----------------------------------------------------

    agents = [
        (
            "A18_AUDITOR",
            "COMPLIANCE",
            "READY"
        ),
        (
            "A18_MENTAL_GUARD",
            "HUMAN_RELIABILITY",
            "READY"
        ),
        (
            "A18_WATCHDOG",
            "OPERATIONS",
            "READY"
        ),
        (
            "A18_FINANCE",
            "FINANCE",
            "READY"
        )
    ]

    for name, domain, status in agents:

        cursor.execute("""
            INSERT OR IGNORE INTO agents
            (
                name,
                domain,
                status
            )
            VALUES (?, ?, ?)
        """, (
            name,
            domain,
            status
        ))

    # -----------------------------------------------------
    # LEGACY TASK MIGRATION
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

            if issue not in task_text:
                continue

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
                SET
                    risk_id=?,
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
# DECISION IDEMPOTENCY
# =========================================================

def find_active_decision(
    cursor,
    risk_id,
    action,
    agent,
    priority
):

    cursor.execute("""
        SELECT
            id,
            risk_id,
            action,
            agent,
            priority,
            created_at
        FROM decisions
        WHERE risk_id=?
          AND action=?
          AND agent=?
          AND priority=?
        ORDER BY id DESC
        LIMIT 1
    """, (
        risk_id,
        action,
        agent,
        priority
    ))

    return cursor.fetchone()


# =========================================================
# TASK IDEMPOTENCY
# =========================================================

def find_active_task(cursor, risk_id):

    cursor.execute("""
        SELECT
            id,
            task,
            status,
            owner,
            priority
        FROM tasks
        WHERE risk_id=?
          AND status IN (
              'CREATED',
              'IN_PROGRESS',
              'BLOCKED',
              'SUBMITTED'
          )
        ORDER BY id DESC
        LIMIT 1
    """, (risk_id,))

    return cursor.fetchone()


# =========================================================
# TASK EVENT
# =========================================================

def log_event(
    cursor,
    task_id,
    event,
    actor,
    details=""
):

    cursor.execute("""
        INSERT INTO task_events
        (
            task_id,
            event,
            actor,
            details,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        task_id,
        event,
        actor,
        details,
        now()
    ))


# =========================================================
# EVIDENCE HASH
# =========================================================

def hash_file(path):

    if not path:
        return None

    if not os.path.isfile(path):
        return None

    digest = hashlib.sha256()

    with open(
        path,
        "rb"
    ) as f:

        while True:

            chunk = f.read(1024 * 1024)

            if not chunk:
                break

            digest.update(chunk)

    return digest.hexdigest()


# =========================================================
# DEMO EVIDENCE
#
# Only creates a harmless internal test artifact.
# No real operational evidence is fabricated.
# =========================================================

def create_demo_evidence():

    evidence_dir = os.path.join(
        BASE,
        "data",
        "a18os_evidence"
    )

    os.makedirs(
        evidence_dir,
        exist_ok=True
    )

    path = os.path.join(
        evidence_dir,
        "self_test.txt"
    )

    payload = {
        "system": "A18.OS",
        "version": "2.3",
        "type": "SELF_TEST",
        "timestamp": now(),
        "note": "Synthetic verification artifact"
    }

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            payload,
            f,
            indent=2,
            ensure_ascii=False
        )

    return path


# =========================================================
# AUTOPILOT
# =========================================================

def run_cycle():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cycle_time = now()

    dt = datetime.datetime.now()

    cycle_id = dt.strftime(
        "cycle_%Y%m%d_%H%M%S"
    )

    print("=" * 72)
    print(
        "A18.OS 2.3 - VERIFICATION & EVIDENCE GATE"
    )
    print(
        "Decision Idempotency + Evidence + Verification"
    )
    print("=" * 72)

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
        f"[1/6] SCAN...          Found: {len(problems)}"
    )

    # -----------------------------------------------------
    # DECIDE
    # -----------------------------------------------------

    decisions_new = 0
    decisions_reused = 0
    decisions = []

    for problem in problems:

        decision = make_decision(problem)

        existing = find_active_decision(
            cursor,
            decision["risk_id"],
            decision["action"],
            decision["agent"],
            decision["priority"]
        )

        if existing:

            decisions_reused += 1

        else:

            cursor.execute("""
                INSERT INTO decisions
                (
                    risk_id,
                    action,
                    agent,
                    priority,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                decision["risk_id"],
                decision["action"],
                decision["agent"],
                decision["priority"],
                cycle_time
            ))

            decisions_new += 1

        decisions.append(decision)

    print(
        f"[2/6] DECIDE...        "
        f"New: {decisions_new}, "
        f"Reused: {decisions_reused}"
    )

    # -----------------------------------------------------
    # EXECUTE
    # -----------------------------------------------------

    tasks_created = 0
    tasks_reused = 0

    for problem, decision in zip(
        problems,
        decisions
    ):

        risk_id = problem[0]

        active = find_active_task(
            cursor,
            risk_id
        )

        if active:

            tasks_reused += 1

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
            VALUES (?, 'CREATED', ?, ?, ?, ?, NULL)
        """, (
            task_text,
            cycle_time,
            risk_id,
            decision["agent"],
            decision["priority"]
        ))

        task_id = cursor.lastrowid

        log_event(
            cursor,
            task_id,
            "CREATED",
            "A18.OS",
            "Task created by idempotent executor"
        )

        tasks_created += 1

    print(
        f"[3/6] EXECUTE...       "
        f"New: {tasks_created}, "
        f"Reused: {tasks_reused}"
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
            cycle_time,
            decision["agent"]
        ))

    print(
        "[4/6] AGENTS...        Registry synchronized"
    )

    # -----------------------------------------------------
    # EVIDENCE GATE
    # -----------------------------------------------------

    evidence_count = 0

    cursor.execute("""
        SELECT id
        FROM tasks
        WHERE status IN (
            'CREATED',
            'IN_PROGRESS',
            'BLOCKED',
            'SUBMITTED'
        )
    """)

    active_tasks = cursor.fetchall()

    for (task_id,) in active_tasks:

        cursor.execute("""
            SELECT id
            FROM evidence
            WHERE task_id=?
            ORDER BY id DESC
            LIMIT 1
        """, (task_id,))

        evidence = cursor.fetchone()

        if evidence:
            evidence_count += 1

    print(
        f"[5/6] EVIDENCE...      "
        f"Verified artifacts present: {evidence_count}"
    )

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
        decisions_new,
        tasks_created,
        cycle_time
    ))

    conn.commit()

    print(
        "[6/6] LEARN...         Cycle logged"
    )

    # -----------------------------------------------------
    # EXECUTIVE REPORT
    # -----------------------------------------------------

    print()
    print("=" * 72)
    print("A18 EXECUTIVE REPORT")
    print("=" * 72)

    print(
        f"Cycle:              {cycle_id}"
    )

    print(
        f"Open risks:         {len(problems)}"
    )

    print(
        f"New decisions:      {decisions_new}"
    )

    print(
        f"Reused decisions:   {decisions_reused}"
    )

    print(
        f"New tasks:          {tasks_created}"
    )

    print(
        f"Reused tasks:       {tasks_reused}"
    )

    print(
        f"Evidence artifacts: {evidence_count}"
    )

    print()
    print(
        "VERIFICATION POLICY"
    )
    print("-" * 72)

    print(
        "NO EVIDENCE"
        " -> NO VERIFICATION"
        " -> NO RISK CLOSURE"
    )

    print(
        "P1/P2 require human verification."
    )

    print(
        "A18 does not diagnose personnel."
    )

    print(
        "A18 does not impose personnel decisions."
    )

    print(
        "Human authority remains final."
    )

    print()
    print(
        "ACTIVE RISK CONTROL"
    )
    print("-" * 72)

    for problem, decision in zip(
        problems,
        decisions
    ):

        active = find_active_task(
            cursor,
            problem[0]
        )

        if active:

            print(
                f"Risk #{problem[0]} "
                f"[{problem[3]}] "
                f"{problem[1]}"
            )

            print(
                f"  Decision: "
                f"{decision['action']}"
            )

            print(
                f"  Agent:    "
                f"{decision['agent']}"
            )

            print(
                f"  Task:     "
                f"#{active[0]} "
                f"[{active[2]}]"
            )

            cursor.execute("""
                SELECT COUNT(*)
                FROM evidence
                WHERE task_id=?
            """, (active[0],))

            ev_count = cursor.fetchone()[0]

            print(
                f"  Evidence: "
                f"{ev_count}"
            )

    print()
    print(
        "DATABASE"
    )
    print("-" * 72)

    for table in [
        "risks",
        "tasks",
        "decisions",
        "agents",
        "cycles",
        "evidence",
        "verifications",
        "task_events"
    ]:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        print(
            f"{table.capitalize():20}"
            f"{cursor.fetchone()[0]}"
        )

    conn.close()


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    init_db()
    run_cycle()
