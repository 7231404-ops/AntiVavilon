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


def all_rows(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchall()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def current_state(cur, task_id):
    task = one(cur, """
        SELECT id, risk_id, status, completed_at
        FROM tasks
        WHERE id=?
    """, (task_id,))

    risk = one(cur, """
        SELECT id, status
        FROM risks
        WHERE id=?
    """, (task[1],))

    return task, risk


def current_evidence(cur, task_id):
    return one(cur, """
        SELECT id, task_id, evidence_type, path, sha256,
               description, created_at, created_by
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id,))


def current_pass(cur, task_id, evidence_id):
    return one(cur, """
        SELECT id, task_id, evidence_id, result, verifier, created_at
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
    """, (task_id, evidence_id))


def latest_event(cur, task_id, event):
    return one(cur, """
        SELECT id, event, actor, details, created_at
        FROM task_events
        WHERE task_id=?
          AND event=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id, event))


def assert_open(cur, task_id):
    task, risk = current_state(cur, task_id)

    assert task[2] == "OPEN", f"TASK NOT OPEN: {task}"
    assert risk[1] == "OPEN", f"RISK NOT OPEN: {risk}"


def assert_closed(cur, task_id):
    task, risk = current_state(cur, task_id)

    assert task[2] == "CLOSED", f"TASK NOT CLOSED: {task}"
    assert risk[1] == "CLOSED", f"RISK NOT CLOSED: {risk}"


def create_evidence(cur, task_id, cycle, actor):
    base = Path("data/forensic/a18os_2_3_5_test")
    base.mkdir(parents=True, exist_ok=True)

    path = base / f"n9_cycle_{cycle}_evidence.txt"

    path.write_text(
        f"A18.OS 2.3.5 N9 cycle {cycle} evidence.\n"
        f"Created by {actor}.\n"
        f"Timestamp {now()}.\n",
        encoding="utf-8"
    )

    digest = sha256(path)

    cur.execute("""
        INSERT INTO evidence
        (
            task_id,
            evidence_type,
            path,
            sha256,
            description,
            created_at,
            created_by
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        task_id,
        f"N9_CYCLE_{cycle}",
        str(path),
        digest,
        f"N9 cycle {cycle} evidence",
        now(),
        actor
    ))

    evidence_id = cur.lastrowid
    return evidence_id, path, digest


def verify_evidence(cur, task_id, evidence_id, actor):
    evidence = one(cur, """
        SELECT id, task_id, path, sha256
        FROM evidence
        WHERE id=? AND task_id=?
    """, (evidence_id, task_id))

    assert evidence is not None

    actual = sha256(evidence[2])

    assert actual == evidence[3], (
        f"SHA mismatch: stored={evidence[3]} actual={actual}"
    )

    assert current_pass(cur, task_id, evidence_id) is None

    cur.execute("""
        INSERT INTO verifications
        (
            task_id,
            evidence_id,
            result,
            verifier,
            comment,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        task_id,
        evidence_id,
        "PASS",
        actor,
        f"N9 fresh human verification of Evidence #{evidence_id}",
        now()
    ))

    verification_id = cur.lastrowid

    cur.execute("""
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
        "HUMAN_VERIFICATION_PASS",
        actor,
        f"Human PASS for current evidence #{evidence_id}; "
        f"verification #{verification_id}",
        now()
    ))

    return verification_id


def detect_reopen(cur, task_id):
    task, risk = current_state(cur, task_id)
    evidence = current_evidence(cur, task_id)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"
    assert evidence is not None

    evidence_id = evidence[0]

    assert current_pass(cur, task_id, evidence_id) is None

    closure = latest_event(
        cur,
        task_id,
        "HUMAN_CLOSURE_CONFIRMED"
    )

    assert closure is not None

    # ------------------------------------------------------------
    # Causal ordering must NOT depend on second-resolution
    # timestamps. SQLite INTEGER primary keys are monotonic within
    # this append-only forensic sequence.
    #
    # Latest HUMAN_CLOSURE_CONFIRMED contains the evidence ID that
    # was used for that closure:
    #
    #   Evidence #6
    #
    # A newly appearing evidence record must have a greater ID.
    # ------------------------------------------------------------

    import re

    match = re.search(
        r"Evidence #(\d+)",
        closure[3]
    )

    assert match is not None, (
        f"Cannot determine evidence ID from closure #{closure[0]}"
    )

    closed_evidence_id = int(match.group(1))

    assert evidence_id > closed_evidence_id, (
        f"Evidence #{evidence_id} is not newer than "
        f"closed Evidence #{closed_evidence_id}"
    )

    existing = one(cur, """
        SELECT id
        FROM task_events
        WHERE task_id=?
          AND event='REOPEN_REQUIRED'
          AND details LIKE ?
        ORDER BY id DESC
        LIMIT 1
    """, (
        task_id,
        f"%Evidence #{evidence_id}%"
    ))

    if existing:
        return existing[0]

    details = (
        f"Evidence #{evidence_id} appeared after human closure. "
        f"Previous closed evidence #{closed_evidence_id}. "
        f"Current evidence has no human PASS. "
        f"Explicit human reopen required."
    )

    cur.execute("""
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
        "REOPEN_REQUIRED",
        "A18.OS",
        details,
        now()
    ))

    return cur.lastrowid


def human_reopen(cur, task_id, evidence_id, actor):
    task, risk = current_state(cur, task_id)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    assert current_pass(cur, task_id, evidence_id) is None

    cur.execute("""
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
        "HUMAN_REOPEN_CONFIRMED",
        actor,
        (
            f"Explicit human reopen. Evidence #{evidence_id}. "
            f"Fresh verification required."
        ),
        now()
    ))

    event_id = cur.lastrowid

    cur.execute("""
        UPDATE tasks
        SET status='OPEN',
            completed_at=NULL
        WHERE id=?
    """, (task_id,))

    cur.execute("""
        UPDATE risks
        SET status='OPEN'
        WHERE id=?
    """, (risk[0],))

    return event_id


def human_close(cur, task_id, evidence_id, verification_id, actor):
    task, risk = current_state(cur, task_id)

    assert task[2] == "OPEN"
    assert risk[1] == "OPEN"

    evidence = one(cur, """
        SELECT id, path, sha256
        FROM evidence
        WHERE id=? AND task_id=?
    """, (evidence_id, task_id))

    assert evidence is not None

    assert sha256(evidence[1]) == evidence[2]

    verification = one(cur, """
        SELECT id, evidence_id, result
        FROM verifications
        WHERE id=? AND task_id=?
    """, (verification_id, task_id))

    assert verification is not None
    assert verification[1] == evidence_id
    assert verification[2] == "PASS"

    cur.execute("""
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
        "HUMAN_CLOSURE_CONFIRMED",
        actor,
        (
            f"Explicit human closure. "
            f"Evidence #{evidence_id}; "
            f"Verification #{verification_id}; "
            f"SHA-256 verified."
        ),
        now()
    ))

    closure_event_id = cur.lastrowid

    completed = now()

    cur.execute("""
        UPDATE tasks
        SET status='CLOSED',
            completed_at=?
        WHERE id=?
    """, (completed, task_id))

    cur.execute("""
        UPDATE risks
        SET status='CLOSED'
        WHERE id=?
    """, (risk[0],))

    cur.execute("""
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
        "RISK_CLOSED",
        actor,
        (
            f"Risk #{risk[0]} closed by explicit human action. "
            f"Evidence #{evidence_id}; "
            f"Verification #{verification_id}; "
            f"Closure event #{closure_event_id}."
        ),
        now()
    ))

    return closure_event_id, cur.lastrowid


def run_cycle(conn, task_id, cycle):
    cur = conn.cursor()

    print()
    print("=" * 72)
    print(f"N9 CYCLE {cycle}")
    print("=" * 72)

    actor = f"N9_CYCLE_{cycle}_HUMAN"

    # ------------------------------------------------------------
    # Every cycle starts CLOSED.
    # ------------------------------------------------------------

    assert_closed(cur, task_id)

    # ------------------------------------------------------------
    # New evidence appears.
    # ------------------------------------------------------------

    evidence_id, path, digest = create_evidence(
        cur,
        task_id,
        cycle,
        actor
    )

    conn.commit()

    print(f"NEW EVIDENCE       : #{evidence_id}")
    print(f"SHA256             : {digest}")

    # Invariant I12:
    # New evidence alone MUST NOT mutate state.

    assert_closed(cur, task_id)

    # Old PASSes must not authorize current evidence.

    old_passes = all_rows(cur, """
        SELECT id, evidence_id, result
        FROM verifications
        WHERE task_id=?
          AND result='PASS'
    """, (task_id,))

    assert all(
        row[1] != evidence_id
        for row in old_passes
    )

    print("I12 NO AUTO STATE MUTATION       : PASS")
    print("I2  STALE PASS PROTECTION        : PASS")

    # ------------------------------------------------------------
    # Detection gate.
    # ------------------------------------------------------------

    reopen_event = detect_reopen(cur, task_id)
    conn.commit()

    assert reopen_event is not None
    assert_closed(cur, task_id)

    print(f"REOPEN_REQUIRED EVENT: #{reopen_event}")
    print("I1  NEW EVIDENCE => REOPEN_REQUIRED : PASS")
    print("I3  NO AUTOMATIC REOPEN             : PASS")

    # ------------------------------------------------------------
    # Explicit human reopen.
    # ------------------------------------------------------------

    human_reopen_event = human_reopen(
        cur,
        task_id,
        evidence_id,
        actor
    )

    conn.commit()

    assert_open(cur, task_id)

    print(
        f"HUMAN_REOPEN_CONFIRMED: "
        f"#{human_reopen_event}"
    )
    print("I4  HUMAN REOPEN => OPEN             : PASS")

    # Current evidence still has no PASS.

    assert current_pass(
        cur,
        task_id,
        evidence_id
    ) is None

    print("I5  CURRENT EVIDENCE REQUIRES PASS   : PASS")

    # ------------------------------------------------------------
    # Fresh human verification.
    # ------------------------------------------------------------

    verification_id = verify_evidence(
        cur,
        task_id,
        evidence_id,
        actor
    )

    conn.commit()

    assert_open(cur, task_id)

    current = current_pass(
        cur,
        task_id,
        evidence_id
    )

    assert current is not None
    assert current[0] == verification_id

    print(
        f"HUMAN_VERIFICATION_PASS: "
        f"#{verification_id}"
    )
    print("I6  PASS DOES NOT AUTO-CLOSE          : PASS")

    # ------------------------------------------------------------
    # Explicit human closure.
    # ------------------------------------------------------------

    closure_event, risk_closed_event = human_close(
        cur,
        task_id,
        evidence_id,
        verification_id,
        actor
    )

    conn.commit()

    assert_closed(cur, task_id)

    print(
        f"HUMAN_CLOSURE_CONFIRMED: "
        f"#{closure_event}"
    )

    print(
        f"RISK_CLOSED: "
        f"#{risk_closed_event}"
    )

    print("I7  HUMAN CLOSE REQUIRES CURRENT PASS : PASS")
    print("I8  HUMAN CLOSURE => CLOSED            : PASS")

    # ------------------------------------------------------------
    # Closure must reference current evidence + verification.
    # ------------------------------------------------------------

    closure = one(cur, """
        SELECT id, actor, details
        FROM task_events
        WHERE id=?
    """, (closure_event,))

    assert closure[1] == actor
    assert f"Evidence #{evidence_id}" in closure[2]
    assert f"Verification #{verification_id}" in closure[2]

    print("I10 CLOSURE REFERENCES CURRENT ARTIFACTS : PASS")

    # ------------------------------------------------------------
    # Final cycle invariant.
    # ------------------------------------------------------------

    task, risk = current_state(cur, task_id)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    print()
    print(
        f"CYCLE {cycle}: PASS "
        f"(Evidence #{evidence_id} / "
        f"Verification #{verification_id})"
    )


def main():
    parser = argparse.ArgumentParser(
        description="A18.OS 2.3.5 N9 cycle-agnostic regression harness"
    )

    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--cycles", type=int, default=3)

    args = parser.parse_args()

    assert args.cycles >= 1

    conn = sqlite3.connect(args.db)

    try:
        for cycle in range(1, args.cycles + 1):
            run_cycle(
                conn,
                args.task,
                cycle
            )

        cur = conn.cursor()

        print()
        print("=" * 72)
        print("A18.OS 2.3.5 — N9 CYCLE-AGNOSTIC REGRESSION")
        print("=" * 72)

        task, risk = current_state(
            cur,
            args.task
        )

        evidence = current_evidence(
            cur,
            args.task
        )

        verification = current_pass(
            cur,
            args.task,
            evidence[0]
        )

        print()
        print("FINAL RISK:", risk)
        print("FINAL TASK:", task)
        print("CURRENT EVIDENCE:", evidence[0])
        print("CURRENT VERIFICATION:", verification[0])

        assert risk[1] == "CLOSED"
        assert task[2] == "CLOSED"
        assert verification[1] == args.task
        assert verification[2] == evidence[0]
        assert verification[3] == "PASS"

        print()
        print("=" * 72)
        print("N9 REGRESSION: PASS")
        print("=" * 72)

        print(
            f"Cycles executed          : {args.cycles}"
        )
        print(
            "Hardcoded evidence IDs   : NONE"
        )
        print(
            "Hardcoded verification IDs: NONE"
        )
        print(
            "Cycle-agnostic invariants : PASS"
        )
        print(
            "Final state               : CLOSED"
        )
        print()
        print(
            "CLOSED → NEW EVIDENCE → "
            "REOPEN_REQUIRED → HUMAN_REOPEN"
        )
        print(
            "→ FRESH VERIFICATION → "
            "HUMAN CLOSURE → CLOSED"
        )
        print()
        print(
            "A18.OS 2.3.5 N9 STATE MACHINE: PASS"
        )
        print("=" * 72)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
