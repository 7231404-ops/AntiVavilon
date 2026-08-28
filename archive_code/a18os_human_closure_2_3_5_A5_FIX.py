#!/usr/bin/env python3

import argparse
import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def one(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


def main():
    parser = argparse.ArgumentParser(
        description="A18.OS 2.3.5 explicit human closure gate"
    )
    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--actor", required=True)

    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    cur = conn.cursor()

    TASK = args.task

    print("=" * 72)
    print("A18.OS 2.3.5 — EXPLICIT HUMAN CLOSURE GATE")
    print("=" * 72)

    # ============================================================
    # 1. CURRENT STATE
    # ============================================================

    task = one(
        cur,
        """
        SELECT id, risk_id, task, status, owner, priority, completed_at
        FROM tasks
        WHERE id=?
        """,
        (TASK,)
    )

    if not task:
        raise SystemExit(f"ERROR: TASK #{TASK} NOT FOUND")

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

    print("\nTASK:")
    print(task)

    print("\nRISK:")
    print(risk)

    assert task[3] == "OPEN"
    assert risk[4] == "OPEN"

    # ============================================================
    # 2. CURRENT EVIDENCE
    # ============================================================

    evidence = one(
        cur,
        """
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
        """,
        (TASK,)
    )

    if not evidence:
        raise SystemExit("ERROR: NO EVIDENCE")

    evidence_id = evidence[0]

    print("\nCURRENT EVIDENCE:")
    print(evidence)

    # ============================================================
    # 3. ACTUAL SHA-256 INTEGRITY
    # ============================================================

    evidence_path = Path(evidence[3])

    if not evidence_path.exists():
        raise SystemExit(
            f"ERROR: EVIDENCE FILE MISSING: {evidence_path}"
        )

    actual_sha256 = hashlib.sha256(
        evidence_path.read_bytes()
    ).hexdigest()

    stored_sha256 = evidence[4]

    print("\nSTORED SHA256:")
    print(stored_sha256)

    print("\nACTUAL SHA256:")
    print(actual_sha256)

    assert actual_sha256 == stored_sha256

    print("\nEVIDENCE INTEGRITY: PASS")

    # ============================================================
    # 4. CURRENT HUMAN PASS
    # ============================================================

    verification = one(
        cur,
        """
        SELECT
            id,
            task_id,
            evidence_id,
            result,
            verifier,
            comment,
            created_at
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
        """,
        (TASK, evidence_id)
    )

    print("\nCURRENT HUMAN VERIFICATION:")
    print(verification)

    if not verification:
        raise SystemExit(
            "ERROR: CURRENT EVIDENCE HAS NO HUMAN PASS"
        )

    verification_id = verification[0]

    assert verification[1] == TASK
    assert verification[2] == evidence_id
    assert verification[3] == "PASS"

    print("\nCURRENT HUMAN VERIFICATION: PASS")

    # ============================================================
    # 5. STALE PASS PROTECTION
    # ============================================================

    all_passes = cur.execute(
        """
        SELECT id, evidence_id, result, verifier
        FROM verifications
        WHERE task_id=?
          AND result='PASS'
        ORDER BY id
        """,
        (TASK,)
    ).fetchall()

    print("\nALL HUMAN PASSES:")
    for row in all_passes:
        print(" ", row)

    # At least one pass must belong to current evidence.
    assert any(
        row[1] == evidence_id
        for row in all_passes
    )

    print(
        "\nSTALE PASS CHECK: PASS "
        f"(current evidence #{evidence_id})"
    )

    # ============================================================
    # 6. PREVIOUS CLOSURE CHECK
    # ============================================================

    previous_closure = one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_CLOSURE_CONFIRMED'
        ORDER BY id DESC
        LIMIT 1
        """,
        (TASK,)
    )

    print("\nPREVIOUS HUMAN CLOSURE:")
    print(previous_closure)

    # Current state is OPEN, therefore this must not be an
    # already-closed current cycle.
    #
    # A previous closure is acceptable only because the task
    # was explicitly reopened before reaching this point.

    reopen = one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_REOPEN_CONFIRMED'
        ORDER BY id DESC
        LIMIT 1
        """,
        (TASK,)
    )

    print("\nLATEST HUMAN REOPEN:")
    print(reopen)

    if not reopen:
        raise SystemExit(
            "ERROR: CURRENT OPEN CYCLE HAS NO HUMAN REOPEN"
        )

    # ============================================================
    # ============================================================
    # 6.5 A5 VERIFIER AUTHORIZATION
    # ============================================================
    #
    # SECURITY INVARIANT:
    # A PASS verification is valid for closure only when the
    # verifier itself exists in the trusted human registry
    # and has ACTIVE authorization.
    #
    # IMPORTANT:
    # --actor is NOT the authority source for verification.
    # Authority is resolved from verifications.verifier.
    # ============================================================

    verifier_name = verification[4]

    authorized_verifier = one(
        cur,
        """
        SELECT id, name, role, status
        FROM human_verifiers
        WHERE name=?
        """,
        (verifier_name,)
    )

    print("\nVERIFIER AUTHORIZATION:")
    print("Verifier:", verifier_name)
    print("Registry:", authorized_verifier)

    if not authorized_verifier:
        raise SystemExit(
            "ERROR: VERIFIER AUTHORIZATION FAILED: "
            f"{verifier_name!r} is not registered"
        )

    if authorized_verifier[3] != "ACTIVE":
        raise SystemExit(
            "ERROR: VERIFIER AUTHORIZATION FAILED: "
            f"{verifier_name!r} status={authorized_verifier[3]!r}"
        )

    print("VERIFIER AUTHORIZATION: PASS")

    # 7. VERIFY CURRENT CYCLE HAS NO CLOSURE AFTER REOPEN
    # ============================================================

    post_reopen_closure = cur.execute(
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND id > ?
          AND event IN (
              'HUMAN_CLOSURE_CONFIRMED',
              'RISK_CLOSED'
          )
        ORDER BY id
        """,
        (TASK, reopen[0])
    ).fetchall()

    print("\nPOST-REOPEN CLOSURE EVENTS:")
    for row in post_reopen_closure:
        print(" ", row)

    assert not post_reopen_closure

    # ============================================================
    # 8. EXPLICIT HUMAN CLOSURE
    # ============================================================

    details = (
        f"Explicit human closure. "
        f"Evidence #{evidence_id}; "
        f"Verification #{verification_id}; "
        f"SHA-256 verified; "
        f"human actor={args.actor}; "
        f"previous state OPEN after explicit human reopen."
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
            TASK,
            "HUMAN_CLOSURE_CONFIRMED",
            args.actor,
            details,
            now()
        )
    )

    closure_event_id = cur.lastrowid

    # Only explicit human action may perform the state transition.
    cur.execute(
        """
        UPDATE tasks
        SET status='CLOSED',
            completed_at=?
        WHERE id=?
        """,
        (now(), TASK)
    )

    cur.execute(
        """
        UPDATE risks
        SET status='CLOSED'
        WHERE id=?
        """,
        (task[1],)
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
            TASK,
            "RISK_CLOSED",
            args.actor,
            (
                f"Risk #{task[1]} closed by explicit human action. "
                f"Evidence #{evidence_id}; "
                f"Verification #{verification_id}; "
                f"Closure event #{closure_event_id}."
            ),
            now()
        )
    )

    risk_closed_event_id = cur.lastrowid

    conn.commit()

    # ============================================================
    # 9. FINAL FORENSIC STATE
    # ============================================================

    task_after = one(
        cur,
        """
        SELECT id, risk_id, status, owner, priority, completed_at
        FROM tasks
        WHERE id=?
        """,
        (TASK,)
    )

    risk_after = one(
        cur,
        """
        SELECT id, domain, level, status
        FROM risks
        WHERE id=?
        """,
        (task[1],)
    )

    closure = one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE id=?
        """,
        (closure_event_id,)
    )

    risk_closed = one(
        cur,
        """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE id=?
        """,
        (risk_closed_event_id,)
    )

    print("\n" + "=" * 72)
    print("EXPLICIT HUMAN CLOSURE RESULT")
    print("=" * 72)

    print("\nCLOSURE EVENT:")
    print(closure)

    print("\nRISK CLOSED EVENT:")
    print(risk_closed)

    print("\nRISK AFTER:")
    print(risk_after)

    print("\nTASK AFTER:")
    print(task_after)

    assert risk_after[3] == "CLOSED"
    assert task_after[2] == "CLOSED"

    # Cycle-agnostic validation:
    # current evidence/verification IDs must be derived from the DB,
    # never hardcoded to historical fixture IDs.
    assert evidence_id == evidence[0]
    assert verification_id == verification[0]
    assert verification[2] == evidence_id
    assert verification[3] == "PASS"

    assert closure[2] == args.actor
    assert f"Evidence #{evidence_id}" in closure[3]
    assert f"Verification #{verification_id}" in closure[3]

    print("\n" + "=" * 72)
    print("A18.OS 2.3.5 HUMAN CLOSURE GATE: PASS")
    print("=" * 72)

    print("Current evidence       :", evidence_id)
    print("Current verification   :", verification_id)
    print("Evidence integrity     : PASS")
    print("Human verification     : PASS")
    print("Human reopen           : PASS")
    print("Explicit human closure : PASS")
    print("Risk status            : CLOSED")
    print("Task status            : CLOSED")
    print()
    print("NO AUTOMATIC CLOSURE.")
    print("CLOSURE IS EXPLICITLY HUMAN-AUTHORIZED.")
    print()
    print("A18.OS 2.3.5 FULL CLOSE TRANSITION: PASS")
    print("=" * 72)

    conn.close()


if __name__ == "__main__":
    main()
