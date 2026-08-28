#!/usr/bin/env python3

import sqlite3
import datetime
import argparse
import os
import uuid
import hashlib

# =========================================================
# A18.OS 2.3.1
# FORENSIC EVENT LEDGER
#
# Signal
#   -> Risk
#   -> Decision
#   -> Task
#   -> Agent
#   -> Evidence
#   -> Verification
#   -> Closure
#
# PRINCIPLES
#
# 1. Every important state transition is logged.
# 2. Reuse is also an auditable event.
# 3. No evidence -> no verification.
# 4. No verification -> no closure.
# 5. Human authority remains final.
# 6. Cycle IDs are collision-resistant.
# =========================================================


parser = argparse.ArgumentParser(
    description="A18.OS 2.3.1 Forensic Event Ledger"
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
# TIME / IDS
# =========================================================

def now():

    return datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def cycle_id():

    dt = datetime.datetime.now()

    timestamp = dt.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    return (
        f"cycle_{timestamp}_"
        f"{uuid.uuid4().hex[:8]}"
    )


# =========================================================
# DATABASE HELPERS
# =========================================================

def column_exists(cursor, table, column):

    cursor.execute(
        f"PRAGMA table_info({table})"
    )

    return column in [
        row[1]
        for row in cursor.fetchall()
    ]


def ensure_column(
    cursor,
    table,
    column,
    definition
):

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


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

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
    # FORENSIC EVENT LEDGER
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
    # EVENT LEDGER EXTENSION
    # -----------------------------------------------------

    ensure_column(
        cursor,
        "task_events",
        "risk_id",
        "INTEGER"
    )

    ensure_column(
        cursor,
        "task_events",
        "decision_id",
        "INTEGER"
    )

    ensure_column(
        cursor,
        "task_events",
        "cycle_id",
        "TEXT"
    )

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
# FORENSIC EVENT
# =========================================================

def log_event(
    cursor,
    event,
    actor,
    details="",
    task_id=None,
    risk_id=None,
    decision_id=None,
    current_cycle=None
):

    cursor.execute("""
        INSERT INTO task_events
        (
            task_id,
            event,
            actor,
            details,
            created_at,
            risk_id,
            decision_id,
            cycle_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        task_id,
        event,
        actor,
        details,
        now(),
        risk_id,
        decision_id,
        current_cycle
    ))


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
# DECISION LOOKUP
# =========================================================

def find_decision(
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
# TASK LOOKUP
# =========================================================

def find_active_task(
    cursor,
    risk_id
):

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
# AUTOPILOT
# =========================================================

def run_cycle():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    current_cycle = cycle_id()
    cycle_time = now()

    print("=" * 74)
    print(
        "A18.OS 2.3.1 - FORENSIC EVENT LEDGER"
    )
    print(
        "Risk -> Decision -> Task -> Agent -> "
        "Evidence -> Verification -> Closure"
    )
    print("=" * 74)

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
        f"[1/7] SCAN...          "
        f"Found: {len(problems)}"
    )

    for problem in problems:

        log_event(
            cursor,
            "RISK_DETECTED",
            "A18.OS",
            (
                f"{problem[3]} risk detected: "
                f"{problem[2]}"
            ),
            risk_id=problem[0],
            current_cycle=current_cycle
        )

    # -----------------------------------------------------
    # 2. DECIDE
    # -----------------------------------------------------

    decisions = []
    decision_new = 0
    decision_reused = 0

    for problem in problems:

        decision = make_decision(problem)

        existing = find_decision(
            cursor,
            decision["risk_id"],
            decision["action"],
            decision["agent"],
            decision["priority"]
        )

        if existing:

            decision_id = existing[0]

            decision_reused += 1

            log_event(
                cursor,
                "DECISION_REUSED",
                "A18.OS",
                (
                    f"Existing decision #{decision_id}: "
                    f"{decision['action']}"
                ),
                risk_id=problem[0],
                decision_id=decision_id,
                current_cycle=current_cycle
            )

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

            decision_id = cursor.lastrowid

            decision_new += 1

            log_event(
                cursor,
                "DECISION_CREATED",
                "A18.OS",
                (
                    f"Decision #{decision_id}: "
                    f"{decision['action']}"
                ),
                risk_id=problem[0],
                decision_id=decision_id,
                current_cycle=current_cycle
            )

        decision["decision_id"] = decision_id

        decisions.append(decision)

    print(
        f"[2/7] DECIDE...        "
        f"New: {decision_new}, "
        f"Reused: {decision_reused}"
    )

    # -----------------------------------------------------
    # 3. EXECUTE
    # -----------------------------------------------------

    task_new = 0
    task_reused = 0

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

            task_reused += 1

            log_event(
                cursor,
                "TASK_REUSED",
                "A18.OS",
                (
                    f"Existing task #{active[0]} "
                    f"reused"
                ),
                task_id=active[0],
                risk_id=risk_id,
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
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
            VALUES (?, 'CREATED', ?, ?, ?, ?, NULL)
        """, (
            task_text,
            cycle_time,
            risk_id,
            decision["agent"],
            decision["priority"]
        ))

        task_id = cursor.lastrowid

        task_new += 1

        log_event(
            cursor,
            "TASK_CREATED",
            "A18.OS",
            (
                f"Task #{task_id} created"
            ),
            task_id=task_id,
            risk_id=risk_id,
            decision_id=decision["decision_id"],
            current_cycle=current_cycle
        )

    print(
        f"[3/7] EXECUTE...       "
        f"New: {task_new}, "
        f"Reused: {task_reused}"
    )

    # -----------------------------------------------------
    # 4. AGENTS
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

        log_event(
            cursor,
            "AGENT_ASSIGNED",
            "A18.OS",
            (
                f"Agent {decision['agent']} "
                f"assigned"
            ),
            risk_id=decision["risk_id"],
            decision_id=decision["decision_id"],
            current_cycle=current_cycle
        )

    print(
        "[4/7] AGENTS...        "
        "Registry synchronized"
    )

    # -----------------------------------------------------
    # 5. EVIDENCE GATE
    # -----------------------------------------------------

    evidence_present = 0
    evidence_missing = 0

    for problem in problems:

        risk_id = problem[0]

        active = find_active_task(
            cursor,
            risk_id
        )

        if not active:
            continue

        task_id = active[0]

        cursor.execute("""
            SELECT id
            FROM evidence
            WHERE task_id=?
            ORDER BY id DESC
            LIMIT 1
        """, (task_id,))

        evidence = cursor.fetchone()

        if evidence:

            evidence_present += 1

            log_event(
                cursor,
                "EVIDENCE_PRESENT",
                "A18.OS",
                (
                    f"Evidence #{evidence[0]} "
                    f"available"
                ),
                task_id=task_id,
                risk_id=risk_id,
                current_cycle=current_cycle
            )

        else:

            evidence_missing += 1

            log_event(
                cursor,
                "EVIDENCE_MISSING",
                "A18.OS",
                (
                    "No evidence attached; "
                    "verification blocked"
                ),
                task_id=task_id,
                risk_id=risk_id,
                current_cycle=current_cycle
            )

    print(
        f"[5/7] EVIDENCE...      "
        f"Present: {evidence_present}, "
        f"Missing: {evidence_missing}"
    )

    # -----------------------------------------------------
    # 6. VERIFICATION GATE
    # -----------------------------------------------------

    verification_allowed = 0
    verification_blocked = 0

    cursor.execute("""
        SELECT
            id,
            risk_id
        FROM tasks
        WHERE status IN (
            'CREATED',
            'IN_PROGRESS',
            'BLOCKED',
            'SUBMITTED'
        )
    """)

    active_tasks = cursor.fetchall()

    for task_id, risk_id in active_tasks:

        cursor.execute("""
            SELECT id
            FROM evidence
            WHERE task_id=?
            ORDER BY id DESC
            LIMIT 1
        """, (task_id,))

        evidence = cursor.fetchone()

        if evidence:

            verification_allowed += 1

            log_event(
                cursor,
                "VERIFICATION_ELIGIBLE",
                "A18.OS",
                (
                    f"Evidence #{evidence[0]} "
                    f"permits human verification"
                ),
                task_id=task_id,
                risk_id=risk_id,
                current_cycle=current_cycle
            )

        else:

            verification_blocked += 1

            log_event(
                cursor,
                "VERIFICATION_BLOCKED",
                "A18.OS",
                (
                    "Verification cannot proceed "
                    "without evidence"
                ),
                task_id=task_id,
                risk_id=risk_id,
                current_cycle=current_cycle
            )

    print(
        f"[6/7] VERIFY...        "
        f"Eligible: {verification_allowed}, "
        f"Blocked: {verification_blocked}"
    )

    # -----------------------------------------------------
    # 7. LEARN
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
        current_cycle,
        len(problems),
        decision_new,
        task_new,
        cycle_time
    ))

    log_event(
        cursor,
        "CYCLE_COMPLETED",
        "A18.OS",
        (
            f"Cycle completed: "
            f"{current_cycle}"
        ),
        current_cycle=current_cycle
    )

    conn.commit()

    print(
        "[7/7] LEARN...         "
        "Cycle + forensic events logged"
    )

    # -----------------------------------------------------
    # REPORT
    # -----------------------------------------------------

    print()
    print("=" * 74)
    print("A18 FORENSIC EXECUTIVE REPORT")
    print("=" * 74)

    print(
        f"Cycle:              {current_cycle}"
    )

    print(
        f"Open risks:         {len(problems)}"
    )

    print(
        f"New decisions:      {decision_new}"
    )

    print(
        f"Reused decisions:   {decision_reused}"
    )

    print(
        f"New tasks:          {task_new}"
    )

    print(
        f"Reused tasks:       {task_reused}"
    )

    print(
        f"Evidence present:   {evidence_present}"
    )

    print(
        f"Evidence missing:   {evidence_missing}"
    )

    print(
        f"Verification ready: {verification_allowed}"
    )

    print(
        f"Verification block: {verification_blocked}"
    )

    print()
    print(
        "FORENSIC CHAIN"
    )
    print("-" * 74)

    print(
        "RISK_DETECTED"
        " -> DECISION"
        " -> TASK"
        " -> AGENT"
        " -> EVIDENCE"
        " -> VERIFICATION"
        " -> CLOSURE"
    )

    print()
    print(
        "SAFETY GATE"
    )
    print("-" * 74)

    print(
        "NO EVIDENCE"
        " -> NO VERIFICATION"
        " -> NO RISK CLOSURE"
    )

    print(
        "P1/P2 require human verification."
    )

    print(
        "A18 observes operational signals."
    )

    print(
        "A18 recommends actions."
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
        "DATABASE"
    )
    print("-" * 74)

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
