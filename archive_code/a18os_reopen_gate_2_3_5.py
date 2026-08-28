#!/usr/bin/env python3

import argparse
import sqlite3
from datetime import datetime


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_one(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


def main():

    parser = argparse.ArgumentParser(
        description="A18.OS 2.3.5 REOPEN detection gate"
    )

    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)

    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    cur = conn.cursor()

    task_id = args.task

    task = get_one(
        cur,
        """
        SELECT id, risk_id, task, status, owner, priority, completed_at
        FROM tasks
        WHERE id=?
        """,
        (task_id,)
    )

    if not task:
        raise SystemExit(
            f"ERROR: TASK #{task_id} NOT FOUND"
        )

    risk_id = task[1]

    risk = get_one(
        cur,
        """
        SELECT id, domain, issue, level, status
        FROM risks
        WHERE id=?
        """,
        (risk_id,)
    )

    if not risk:
        raise SystemExit(
            f"ERROR: RISK #{risk_id} NOT FOUND"
        )

    current_evidence = get_one(
        cur,
        """
        SELECT id, task_id, evidence_type, path, sha256,
               description, created_at, created_by
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
        """,
        (task_id,)
    )

    if not current_evidence:
        print("REOPEN GATE: NO EVIDENCE")
        conn.close()
        return 0

    latest_closure = get_one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_CLOSURE_CONFIRMED'
        ORDER BY id DESC
        LIMIT 1
        """,
        (task_id,)
    )

    print("=" * 72)
    print("A18.OS 2.3.5 REOPEN DETECTION GATE")
    print("=" * 72)

    print()
    print("TASK:")
    print(task)

    print()
    print("RISK:")
    print(risk)

    print()
    print("CURRENT EVIDENCE:")
    print(current_evidence)

    print()
    print("LATEST HUMAN CLOSURE:")
    print(latest_closure)

    # ---------------------------------------------------------
    # CLOSED + NEW EVIDENCE
    # ---------------------------------------------------------

    closed = (
        risk[4] == "CLOSED"
        and task[3] == "CLOSED"
    )

    new_after_closure = False

    if latest_closure:
        closure_time = latest_closure[4]
        evidence_time = current_evidence[5]

        if evidence_time > closure_time:
            new_after_closure = True

    if not closed:
        print()
        print("STATE: NOT_CLOSED")
        print("REOPEN_REQUIRED: NO")

        conn.close()
        return 0

    if not new_after_closure:
        print()
        print("STATE: CLOSED_WITHOUT_NEW_EVIDENCE")
        print("REOPEN_REQUIRED: NO")

        conn.close()
        return 0

    # ---------------------------------------------------------
    # CURRENT EVIDENCE MUST HAVE CURRENT PASS
    # ---------------------------------------------------------

    current_evidence_id = current_evidence[0]

    current_pass = get_one(
        cur,
        """
        SELECT id, evidence_id, result, verifier
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
        """,
        (task_id, current_evidence_id)
    )

    print()
    print("CURRENT EVIDENCE ID:", current_evidence_id)
    print("CURRENT PASS:", current_pass)

    if current_pass:
        print()
        print("WARNING:")
        print("Current evidence already has a human PASS.")
        print("No automatic reopen is permitted.")

        conn.close()
        return 0

    # ---------------------------------------------------------
    # IDEMPOTENT REOPEN_REQUIRED EVENT
    # ---------------------------------------------------------

    existing = get_one(
        cur,
        """
        SELECT id
        FROM task_events
        WHERE task_id=?
          AND event='REOPEN_REQUIRED'
          AND details LIKE ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (
            task_id,
            f"%Evidence #{current_evidence_id}%"
        )
    )

    if existing:

        print()
        print("REOPEN_REQUIRED EVENT ALREADY EXISTS:")
        print(f"EVENT #{existing[0]}")

    else:

        details = (
            f"Evidence #{current_evidence_id} appeared after "
            f"human closure. Current evidence has no human PASS. "
            f"Explicit human reopen required."
        )

        cur.execute(
            """
            INSERT INTO task_events
            (
                task_id,
                event,
                actor,
                details,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                task_id,
                "REOPEN_REQUIRED",
                "A18.OS",
                details,
                now()
            )
        )

        event_id = cur.lastrowid

        conn.commit()

        print()
        print("REOPEN_REQUIRED EVENT CREATED")
        print("EVENT ID:", event_id)

    # ---------------------------------------------------------
    # IMPORTANT: NO STATE MUTATION
    # ---------------------------------------------------------

    print()
    print("=" * 72)
    print("REOPEN GATE RESULT")
    print("=" * 72)

    print("REOPEN_REQUIRED: YES")
    print("RISK STATUS:     CLOSED")
    print("TASK STATUS:     CLOSED")
    print("CURRENT EVIDENCE:", current_evidence_id)
    print("CURRENT HUMAN PASS:", current_pass)
    print()
    print("A18.OS DID NOT REOPEN THE RISK.")
    print("A18.OS DID NOT AUTHORIZE THE EVIDENCE.")
    print("EXPLICIT HUMAN REOPEN IS REQUIRED.")

    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
