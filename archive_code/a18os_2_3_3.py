#!/usr/bin/env python3

import sqlite3
import datetime
import argparse
import os
import uuid
import hashlib
import json

# =========================================================
# A18.OS 2.3.2
# EVIDENCE -> HUMAN VERIFICATION -> CLOSURE GATE
#
# Canonical chain:
#
# RISK
#   ->
# DECISION
#   ->
# CURRENT TASK
#   ->
# AGENT
#   ->
# EVIDENCE
#   ->
# INTEGRITY
#   ->
# HUMAN VERIFICATION
#   ->
# CLOSURE
#   ->
# LEARNING
#
# SAFETY:
#
# NO EVIDENCE
#     ->
# NO VERIFICATION
#
# NO HUMAN VERIFICATION
#     ->
# NO CLOSURE
#
# NO CLOSURE
#     ->
# RISK REMAINS OPEN
#
# A18 never self-closes a risk.
# =========================================================


parser = argparse.ArgumentParser(
    description="A18.OS 2.3.2 Evidence Verification Closure Gate"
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


ACTIVE_TASK_STATUSES = (
    "CREATED",
    "IN_PROGRESS",
    "BLOCKED",
    "SUBMITTED"
)


# =========================================================
# TIME / IDS
# =========================================================

def now():
    return datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def make_cycle_id():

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
    # Legacy task migration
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
# CANONICAL CURRENT TASK
#
# Important:
# Several historical tasks may exist for one risk.
#
# Only the newest active task is canonical.
# Historical tasks remain untouched for forensic history.
# =========================================================

def find_current_task(
    cursor,
    risk_id
):

    placeholders = ",".join(
        ["?"] * len(ACTIVE_TASK_STATUSES)
    )

    cursor.execute(
        f"""
        SELECT
            id,
            task,
            status,
            owner,
            priority,
            created_at
        FROM tasks
        WHERE risk_id=?
          AND status IN ({placeholders})
        ORDER BY id DESC
        LIMIT 1
        """,
        (risk_id, *ACTIVE_TASK_STATUSES)
    )

    return cursor.fetchone()


# =========================================================
# EVIDENCE
# =========================================================

def hash_file(path):

    if not path:
        return None

    if not os.path.isfile(path):
        return None

    digest = hashlib.sha256()

    with open(path, "rb") as handle:

        while True:

            chunk = handle.read(
                1024 * 1024
            )

            if not chunk:
                break

            digest.update(chunk)

    return digest.hexdigest()


def verify_evidence_integrity(
    evidence_row
):

    if not evidence_row:
        return False, "NO_EVIDENCE"

    (
        evidence_id,
        task_id,
        evidence_type,
        path,
        expected_sha256,
        description,
        created_at,
        created_by
    ) = evidence_row

    if not path:

        return False, "EVIDENCE_PATH_MISSING"

    if not os.path.isfile(path):

        return False, "EVIDENCE_FILE_MISSING"

    actual_sha256 = hash_file(path)

    if not actual_sha256:

        return False, "HASH_FAILED"

    if not expected_sha256:

        return False, "HASH_MISSING"

    if actual_sha256 != expected_sha256:

        return False, "HASH_MISMATCH"

    return True, "INTEGRITY_OK"


def find_latest_evidence(
    cursor,
    task_id
):

    cursor.execute("""
        SELECT
            id,
            task_id,
            evidence_type,
            path,
            sha256,
            description,
            created_at,
            created_by
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id,))

    return cursor.fetchone()


# =========================================================
# VERIFICATION
#
# A18 does NOT perform human verification.
# This function only determines eligibility.
# =========================================================

def has_successful_human_verification(
    cursor,
    task_id,
    evidence_id
):

    cursor.execute("""
        SELECT id
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
    """, (
        task_id,
        evidence_id
    ))

    return cursor.fetchone()


# =========================================================
# CLOSURE GATE
# =========================================================

def closure_allowed(
    cursor,
    task_id
):

    evidence = find_latest_evidence(
        cursor,
        task_id
    )

    if not evidence:

        return False, "NO_EVIDENCE"

    integrity_ok, integrity_status = (
        verify_evidence_integrity(evidence)
    )

    if not integrity_ok:

        return False, integrity_status

    evidence_id = evidence[0]

    verification = (
        has_successful_human_verification(
            cursor,
            task_id,
            evidence_id
        )
    )

    if not verification:

        return False, "NO_HUMAN_VERIFICATION_FOR_CURRENT_EVIDENCE"

    return True, "CLOSURE_ALLOWED"


# =========================================================
# RUN CYCLE
# =========================================================

def run_cycle():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    current_cycle = make_cycle_id()
    cycle_time = now()

    print("=" * 76)
    print(
        "A18.OS 2.3.2 - EVIDENCE / VERIFICATION / CLOSURE GATE"
    )
    print(
        "Canonical Risk -> Task -> Evidence -> Human Verification -> Closure"
    )
    print("=" * 76)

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
        f"[1/8] SCAN...              "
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
                f"Existing decision #{decision_id}",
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
                f"Decision #{decision_id}",
                risk_id=problem[0],
                decision_id=decision_id,
                current_cycle=current_cycle
            )

        decision["decision_id"] = decision_id

        decisions.append(decision)

    print(
        f"[2/8] DECIDE...            "
        f"New: {decision_new}, "
        f"Reused: {decision_reused}"
    )

    # -----------------------------------------------------
    # 3. CURRENT TASK
    # -----------------------------------------------------

    task_new = 0
    task_reused = 0

    current_tasks = []

    for problem, decision in zip(
        problems,
        decisions
    ):

        risk_id = problem[0]

        active = find_current_task(
            cursor,
            risk_id
        )

        if active:

            task_reused += 1

            task_id = active[0]

            log_event(
                cursor,
                "CURRENT_TASK_SELECTED",
                "A18.OS",
                (
                    f"Canonical current task #{task_id}"
                ),
                task_id=task_id,
                risk_id=risk_id,
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

        else:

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
                f"Task #{task_id} created",
                task_id=task_id,
                risk_id=risk_id,
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

        current_tasks.append(
            (
                problem,
                decision,
                task_id
            )
        )

    print(
        f"[3/8] TASK...              "
        f"New: {task_new}, "
        f"Current/Reused: {task_reused}"
    )

    # -----------------------------------------------------
    # 4. AGENTS
    # -----------------------------------------------------

    for problem, decision, task_id in current_tasks:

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
                f"assigned to task #{task_id}"
            ),
            task_id=task_id,
            risk_id=decision["risk_id"],
            decision_id=decision["decision_id"],
            current_cycle=current_cycle
        )

    print(
        "[4/8] AGENTS...            Registry synchronized"
    )

    # -----------------------------------------------------
    # 5. EVIDENCE GATE
    # -----------------------------------------------------

    evidence_present = 0
    evidence_missing = 0
    evidence_invalid = 0

    task_evidence_state = []

    for problem, decision, task_id in current_tasks:

        evidence = find_latest_evidence(
            cursor,
            task_id
        )

        if not evidence:

            evidence_missing += 1

            state = "MISSING"

            log_event(
                cursor,
                "EVIDENCE_MISSING",
                "A18.OS",
                "No evidence attached",
                task_id=task_id,
                risk_id=problem[0],
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

        else:

            integrity_ok, integrity_status = (
                verify_evidence_integrity(evidence)
            )

            if integrity_ok:

                evidence_present += 1

                state = "VALID"

                log_event(
                    cursor,
                    "EVIDENCE_INTEGRITY_OK",
                    "A18.OS",
                    (
                        f"Evidence #{evidence[0]} "
                        f"SHA-256 verified"
                    ),
                    task_id=task_id,
                    risk_id=problem[0],
                    decision_id=decision["decision_id"],
                    current_cycle=current_cycle
                )

            else:

                evidence_invalid += 1

                state = "INVALID"

                log_event(
                    cursor,
                    "EVIDENCE_INTEGRITY_FAILED",
                    "A18.OS",
                    integrity_status,
                    task_id=task_id,
                    risk_id=problem[0],
                    decision_id=decision["decision_id"],
                    current_cycle=current_cycle
                )

        task_evidence_state.append(
            (
                problem,
                decision,
                task_id,
                state
            )
        )

    print(
        f"[5/8] EVIDENCE...          "
        f"Valid: {evidence_present}, "
        f"Missing: {evidence_missing}, "
        f"Invalid: {evidence_invalid}"
    )

    # -----------------------------------------------------
    # 6. VERIFICATION ELIGIBILITY
    # -----------------------------------------------------

    verification_ready = 0
    verification_blocked = 0

    for (
        problem,
        decision,
        task_id,
        evidence_state
    ) in task_evidence_state:

        if evidence_state == "VALID":

            verification_ready += 1

            log_event(
                cursor,
                "VERIFICATION_ELIGIBLE",
                "A18.OS",
                (
                    "Evidence valid; "
                    "human verification may proceed"
                ),
                task_id=task_id,
                risk_id=problem[0],
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

        else:

            verification_blocked += 1

            log_event(
                cursor,
                "VERIFICATION_BLOCKED",
                "A18.OS",
                (
                    f"Evidence state: "
                    f"{evidence_state}"
                ),
                task_id=task_id,
                risk_id=problem[0],
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

    print(
        f"[6/8] VERIFY...            "
        f"Ready: {verification_ready}, "
        f"Blocked: {verification_blocked}"
    )

    # -----------------------------------------------------
    # 7. CLOSURE GATE
    #
    # A18 NEVER closes automatically.
    # It only reports whether closure prerequisites
    # have been satisfied by a human.
    # -----------------------------------------------------

    closure_allowed_count = 0
    closure_blocked = 0

    for (
        problem,
        decision,
        task_id,
        evidence_state
    ) in task_evidence_state:

        allowed, reason = closure_allowed(
            cursor,
            task_id
        )

        if allowed:

            closure_allowed_count += 1

            log_event(
                cursor,
                "CLOSURE_ELIGIBLE",
                "A18.OS",
                (
                    "Evidence + integrity + "
                    "human PASS verification present"
                ),
                task_id=task_id,
                risk_id=problem[0],
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

        else:

            closure_blocked += 1

            log_event(
                cursor,
                "CLOSURE_BLOCKED",
                "A18.OS",
                reason,
                task_id=task_id,
                risk_id=problem[0],
                decision_id=decision["decision_id"],
                current_cycle=current_cycle
            )

    print(
        f"[7/8] CLOSURE...           "
        f"Eligible: {closure_allowed_count}, "
        f"Blocked: {closure_blocked}"
    )

    # -----------------------------------------------------
    # 8. LEARN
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
        "[8/8] LEARN...             "
        "Cycle + forensic ledger committed"
    )

    # -----------------------------------------------------
    # EXECUTIVE REPORT
    # -----------------------------------------------------

    print()
    print("=" * 76)
    print("A18.OS 2.3.2 EXECUTIVE FORENSIC REPORT")
    print("=" * 76)

    print(
        f"Cycle:                    {current_cycle}"
    )

    print(
        f"Open risks:               {len(problems)}"
    )

    print(
        f"Canonical current tasks:  {len(current_tasks)}"
    )

    print(
        f"New decisions:            {decision_new}"
    )

    print(
        f"Reused decisions:         {decision_reused}"
    )

    print(
        f"New tasks:                {task_new}"
    )

    print(
        f"Current/reused tasks:     {task_reused}"
    )

    print(
        f"Evidence valid:           {evidence_present}"
    )

    print(
        f"Evidence missing:         {evidence_missing}"
    )

    print(
        f"Evidence invalid:         {evidence_invalid}"
    )

    print(
        f"Verification ready:       {verification_ready}"
    )

    print(
        f"Verification blocked:     {verification_blocked}"
    )

    print(
        f"Closure eligible:         {closure_allowed_count}"
    )

    print(
        f"Closure blocked:          {closure_blocked}"
    )

    print()
    print("CANONICAL SAFETY CHAIN")
    print("-" * 76)

    print(
        "RISK"
        " -> DECISION"
        " -> CURRENT TASK"
        " -> AGENT"
        " -> EVIDENCE"
        " -> INTEGRITY"
        " -> HUMAN VERIFICATION"
        " -> CLOSURE"
    )

    print()
    print("NON-BYPASSABLE GATES")
    print("-" * 76)

    print(
        "NO EVIDENCE"
        " -> NO VERIFICATION"
    )

    print(
        "INVALID EVIDENCE"
        " -> NO VERIFICATION"
    )

    print(
        "NO HUMAN PASS"
        " -> NO CLOSURE"
    )

    print(
        "A18 NEVER SELF-CLOSES A RISK"
    )

    print()
    print("ACTIVE RISK CONTROL")
    print("-" * 76)

    for (
        problem,
        decision,
        task_id,
        evidence_state
    ) in task_evidence_state:

        print(
            f"Risk #{problem[0]} "
            f"[{problem[3]}] "
            f"{problem[1]}"
        )

        print(
            f"  Decision:   {decision['action']}"
        )

        print(
            f"  Agent:      {decision['agent']}"
        )

        print(
            f"  Task:       #{task_id}"
        )

        print(
            f"  Evidence:   {evidence_state}"
        )

        allowed, reason = closure_allowed(
            cursor,
            task_id
        )

        print(
            f"  Closure:    "
            f"{'ELIGIBLE' if allowed else 'BLOCKED'}"
            f" ({reason})"
        )

    print()
    print("DATABASE")
    print("-" * 76)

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
            f"{table.capitalize():22}"
            f"{cursor.fetchone()[0]}"
        )

    conn.close()


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    init_db()
    run_cycle()
