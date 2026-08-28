#!/usr/bin/env python3

import argparse
import hashlib
import sqlite3
from pathlib import Path
from datetime import datetime


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def one(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


def main():
    parser = argparse.ArgumentParser(
        description="A18.OS 2.3.5 explicit human reopen gate"
    )
    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--actor", required=True)

    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    cur = conn.cursor()

    task = one(
        cur,
        """
        SELECT id, risk_id, task, status, owner, priority, completed_at
        FROM tasks
        WHERE id=?
        """,
        (args.task,)
    )

    if not task:
        raise SystemExit(f"ERROR: TASK #{args.task} NOT FOUND")

    risk = one(
        cur,
        """
        SELECT id, domain, issue, level, status
        FROM risks
        WHERE id=?
        """,
        (task[1],)
    )

    if not risk:
        raise SystemExit(f"ERROR: RISK #{task[1]} NOT FOUND")

    current_evidence = one(
        cur,
        """
        SELECT id, task_id, evidence_type, path, sha256,
               description, created_at, created_by
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
        """,
        (args.task,)
    )

    reopen_required = one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND event='REOPEN_REQUIRED'
        ORDER BY id DESC
        LIMIT 1
        """,
        (args.task,)
    )

    print("=" * 72)
    print("A18.OS 2.3.5 HUMAN REOPEN GATE")
    print("=" * 72)

    print("\nTASK:")
    print(task)

    print("\nRISK:")
    print(risk)

    print("\nCURRENT EVIDENCE:")
    print(current_evidence)

    print("\nREOPEN REQUIRED:")
    print(reopen_required)

    # ---------------------------------------------------------
    # Preconditions
    # ---------------------------------------------------------

    assert risk[4] == "CLOSED"
    assert task[3] == "CLOSED"
    assert current_evidence is not None
    assert reopen_required is not None

    # ---------------------------------------------------------
    # Evidence integrity gate
    # ---------------------------------------------------------

    # Current evidence must exist physically.
    current_evidence_id = current_evidence[0]
    evidence_path = Path(current_evidence[3])
    expected_sha256 = current_evidence[4]

    assert evidence_path.is_file(), (
        f"CURRENT EVIDENCE FILE MISSING: {evidence_path}"
    )

    actual_sha256 = hashlib.sha256(
        evidence_path.read_bytes()
    ).hexdigest()

    assert actual_sha256 == expected_sha256, (
        "CURRENT EVIDENCE SHA256 MISMATCH: "
        f"expected={expected_sha256} actual={actual_sha256}"
    )

    print("\nEVIDENCE INTEGRITY:")
    print("PATH EXISTS: PASS")
    print("SHA256 MATCH: PASS")

    # Current evidence must NOT already have a PASS.
    current_pass = one(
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
        (args.task, current_evidence_id)
    )

    assert current_pass is None

    # ---------------------------------------------------------
    # Explicit HUMAN REOPEN
    # ---------------------------------------------------------

    existing = one(
        cur,
        """
        SELECT id
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_REOPEN_CONFIRMED'
          AND details LIKE ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (
            args.task,
            f"%Evidence #{current_evidence_id}%"
        )
    )

    if existing:
        print("\nHUMAN REOPEN ALREADY CONFIRMED")
        print("EVENT:", existing[0])
    else:
        details = (
            f"Explicit human reopen. "
            f"Evidence #{current_evidence_id}. "
            f"Previous risk/task state was CLOSED. "
            f"Current evidence requires fresh verification."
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
                args.task,
                "HUMAN_REOPEN_CONFIRMED",
                args.actor,
                details,
                now()
            )
        )

        event_id = cur.lastrowid

        # Reopen task/risk ONLY because explicit human action occurred.
        cur.execute(
            """
            UPDATE tasks
            SET status='OPEN',
                completed_at=NULL
            WHERE id=?
            """,
            (args.task,)
        )

        cur.execute(
            """
            UPDATE risks
            SET status='OPEN'
            WHERE id=?
            """,
            (task[1],)
        )

        conn.commit()

        print("\nHUMAN_REOPEN_CONFIRMED")
        print("EVENT ID:", event_id)

    # ---------------------------------------------------------
    # Final state
    # ---------------------------------------------------------

    task_after = one(
        cur,
        """
        SELECT id, risk_id, status, owner, priority, completed_at
        FROM tasks
        WHERE id=?
        """,
        (args.task,)
    )

    risk_after = one(
        cur,
        """
        SELECT id, level, status
        FROM risks
        WHERE id=?
        """,
        (task[1],)
    )

    print("\n" + "=" * 72)
    print("HUMAN REOPEN RESULT")
    print("=" * 72)

    print("RISK BEFORE: CLOSED")
    print("TASK BEFORE: CLOSED")
    print("CURRENT EVIDENCE:", current_evidence_id)
    print("CURRENT PASS:", current_pass)

    print("\nRISK AFTER:", risk_after)
    print("TASK AFTER:", task_after)

    assert risk_after[2] == "OPEN"
    assert task_after[2] == "OPEN"

    print()
    print("PASS: EXPLICIT HUMAN REOPEN")
    print("A18.OS did not reopen automatically.")
    print("Fresh verification is still required.")
    print("Fresh human closure is still required.")

    conn.close()


if __name__ == "__main__":
    main()
