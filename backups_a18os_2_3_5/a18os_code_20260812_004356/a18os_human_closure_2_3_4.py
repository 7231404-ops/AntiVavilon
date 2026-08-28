#!/usr/bin/env python3

import sqlite3
import argparse
import hashlib
import os
from datetime import datetime


BASE = os.path.expanduser("~/AntiVavilon")
DB = os.path.join(BASE, "a18os.db")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def hash_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)

    return digest.hexdigest()


def latest_evidence(cur, task_id):
    cur.execute("""
        SELECT
            id,
            path,
            sha256
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id,))

    return cur.fetchone()


def verify_current_evidence(cur, task_id):

    evidence = latest_evidence(cur, task_id)

    if not evidence:
        return False, "NO_EVIDENCE", None

    evidence_id, path, expected = evidence

    if not path:
        return False, "EVIDENCE_PATH_MISSING", evidence_id

    if not os.path.isfile(path):
        return False, "EVIDENCE_FILE_MISSING", evidence_id

    actual = hash_file(path)

    if not expected:
        return False, "HASH_MISSING", evidence_id

    if actual != expected:
        return False, "HASH_MISMATCH", evidence_id

    return True, "INTEGRITY_OK", evidence_id


def human_pass(cur, task_id, evidence_id):

    cur.execute("""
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

    return cur.fetchone()


def log_event(
    cur,
    task_id,
    risk_id,
    event,
    actor,
    details
):

    cur.execute("""
        INSERT INTO task_events
        (
            task_id,
            event,
            actor,
            details,
            created_at,
            risk_id
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        task_id,
        event,
        actor,
        details,
        now(),
        risk_id
    ))


def close_task(task_id, verifier):

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            risk_id,
            status
        FROM tasks
        WHERE id=?
    """, (task_id,))

    task = cur.fetchone()

    if not task:
        raise SystemExit(
            f"ERROR: task #{task_id} not found"
        )

    _, risk_id, task_status = task

    print("=" * 72)
    print("A18.OS 2.3.4 HUMAN CLOSURE GATE")
    print("=" * 72)

    print(f"TASK:   #{task_id}")
    print(f"RISK:   #{risk_id}")
    print(f"STATUS: {task_status}")
    print(f"ACTOR:  {verifier}")
    print()

    # -----------------------------------------------------
    # HARD BLOCK: task already closed
    # -----------------------------------------------------

    if task_status == "CLOSED":

        conn.close()

        print("RESULT: ALREADY_CLOSED")
        return

    # -----------------------------------------------------
    # HARD BLOCK: current task must exist in active state
    # -----------------------------------------------------

    active_statuses = (
        "CREATED",
        "IN_PROGRESS",
        "BLOCKED",
        "SUBMITTED"
    )

    if task_status not in active_statuses:

        conn.close()

        print(
            f"RESULT: BLOCKED_INVALID_TASK_STATUS "
            f"({task_status})"
        )

        return

    # -----------------------------------------------------
    # CURRENT EVIDENCE
    # -----------------------------------------------------

    ok, reason, evidence_id = verify_current_evidence(
        cur,
        task_id
    )

    print(
        f"EVIDENCE: "
        f"{evidence_id if evidence_id else 'NONE'}"
    )

    print(
        f"INTEGRITY: {reason}"
    )

    if not ok:

        log_event(
            cur,
            task_id,
            risk_id,
            "HUMAN_CLOSURE_BLOCKED",
            verifier,
            reason
        )

        conn.commit()
        conn.close()

        print(
            f"RESULT: BLOCKED_{reason}"
        )

        return

    # -----------------------------------------------------
    # CURRENT HUMAN VERIFICATION
    # -----------------------------------------------------

    verification = human_pass(
        cur,
        task_id,
        evidence_id
    )

    if not verification:

        log_event(
            cur,
            task_id,
            risk_id,
            "HUMAN_CLOSURE_BLOCKED",
            verifier,
            (
                "Current evidence has no "
                "matching human PASS"
            )
        )

        conn.commit()
        conn.close()

        print(
            "RESULT: BLOCKED_NO_HUMAN_PASS_FOR_CURRENT_EVIDENCE"
        )

        return

    verification_id = verification[0]

    # -----------------------------------------------------
    # EXPLICIT HUMAN CLOSURE
    #
    # This is the ONLY place where task/risk closure
    # is allowed.
    # -----------------------------------------------------

    cur.execute("""
        UPDATE tasks
        SET
            status='CLOSED',
            completed_at=?
        WHERE id=?
    """, (
        now(),
        task_id
    ))

    cur.execute("""
        UPDATE risks
        SET status='CLOSED'
        WHERE id=?
          AND status='OPEN'
    """, (risk_id,))

    if cur.rowcount != 1:

        conn.rollback()

        log_event(
            cur,
            task_id,
            risk_id,
            "HUMAN_CLOSURE_BLOCKED",
            verifier,
            "Risk was not OPEN; transaction aborted"
        )

        conn.commit()
        conn.close()

        print(
            "RESULT: BLOCKED_RISK_NOT_OPEN"
        )

        return

    log_event(
        cur,
        task_id,
        risk_id,
        "HUMAN_CLOSURE_CONFIRMED",
        verifier,
        (
            f"Explicit human closure. "
            f"Evidence #{evidence_id}; "
            f"Verification #{verification_id}"
        )
    )

    log_event(
        cur,
        task_id,
        risk_id,
        "RISK_CLOSED",
        verifier,
        (
            f"Risk #{risk_id} closed by explicit "
            f"human action"
        )
    )

    conn.commit()

    print()
    print("RESULT: CLOSED")
    print(f"RISK #{risk_id}: CLOSED")
    print(f"TASK #{task_id}: CLOSED")
    print(f"EVIDENCE #{evidence_id}: VERIFIED")
    print(f"VERIFICATION #{verification_id}: PASS")
    print()
    print(
        "A18.OS DID NOT SELF-CLOSE THIS RISK."
    )

    conn.close()


def main():

    parser = argparse.ArgumentParser(
        description=(
            "A18.OS explicit Human Closure Gate"
        )
    )

    parser.add_argument(
        "--task",
        type=int,
        required=True
    )

    parser.add_argument(
        "--verifier",
        required=True
    )

    args = parser.parse_args()

    close_task(
        args.task,
        args.verifier
    )


if __name__ == "__main__":
    main()
