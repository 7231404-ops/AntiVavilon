#!/usr/bin/env python3

import argparse
import hashlib
import sqlite3
import subprocess
import sys
from pathlib import Path
from datetime import datetime


BASE = Path("data/forensic/a18os_2_3_5_test")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def one(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


def state(cur, task_id):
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
        SELECT id, path, sha256
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id,))


def sha256(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def create_evidence(cur, task_id, label, actor):
    path = BASE / f"n10_1_{label}.txt"

    path.write_text(
        f"A18.OS 2.3.5 N10.1 adversarial evidence\n"
        f"Label: {label}\n"
        f"Actor: {actor}\n"
        f"Created: {now()}\n",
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
        f"N10_1_{label}",
        str(path),
        digest,
        f"N10.1 adversarial evidence {label}",
        now(),
        actor
    ))

    return cur.lastrowid, path


def run_gate(script, db, task, actor=None):
    cmd = [
        sys.executable,
        script,
        "--db",
        str(db),
        "--task",
        str(task)
    ]

    if actor is not None:
        cmd += ["--actor", actor]

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )


def expect_reject(label, result):
    if result.returncode != 0:
        print(f"{label:<55} PASS")
        return

    raise AssertionError(
        f"{label}: gate unexpectedly accepted operation"
    )


def expect_success(label, result):
    if result.returncode == 0:
        print(f"{label:<55} PASS")
        return

    print(result.stdout)
    print(result.stderr)

    raise AssertionError(
        f"{label}: expected gate success"
    )


def clone_db(source, destination):
    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    destination.write_bytes(
        Path(source).read_bytes()
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--out", required=True)

    args = parser.parse_args()

    source = Path(args.db)
    root = Path(args.out)

    root.mkdir(
        parents=True,
        exist_ok=True
    )

    scripts = {
        "reopen":
            "a18os_reopen_gate_2_3_5.py",

        "human_reopen":
            "a18os_human_reopen_2_3_5.py",

        "human_close":
            "a18os_human_closure_2_3_5.py",
    }

    for name, path in scripts.items():
        if not Path(path).exists():
            raise FileNotFoundError(path)

    print("=" * 72)
    print("A18.OS 2.3.5 — N10.1 ADVERSARIAL REGRESSION")
    print("=" * 72)

    # ============================================================
    # A1
    # NEW EVIDENCE MUST NOT AUTO-REOPEN
    # ============================================================

    db = root / "A1_new_evidence.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A1_NEW_EVIDENCE",
        "N10_ATTACKER"
    )

    conn.commit()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    print("A1 NEW EVIDENCE => NO AUTO-REOPEN".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A2
    # STALE PASS CANNOT CLOSE CURRENT EVIDENCE
    # ============================================================

    db = root / "A2_stale_pass.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A2_STALE_PASS",
        "N10_ATTACKER"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["human_close"],
        db,
        args.task,
        "N10_HUMAN_A2"
    )

    expect_reject(
        "A2 STALE PASS / NO CURRENT PASS => REJECTED",
        result
    )

    # ============================================================
    # A3
    # EVEN FORGED CURRENT PASS MUST NOT AUTO-CLOSE
    # ============================================================

    db = root / "A3_pass_no_close.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A3_PASS_NO_CLOSE",
        "N10_ATTACKER"
    )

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
        args.task,
        evidence_id,
        "PASS",
        "N10_FORGED_TEST",
        "Adversarial forged PASS.",
        now()
    ))

    conn.commit()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    print("A3 PASS DOES NOT AUTO-CLOSE".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A4
    # SYSTEM REOPEN DETECTION MUST NOT REOPEN
    # ============================================================

    db = root / "A4_system_reopen.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A4_SYSTEM_REOPEN",
        "N10_ATTACKER"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["reopen"],
        db,
        args.task
    )

    expect_success(
        "A4 DETECTION => REOPEN_REQUIRED ONLY",
        result
    )

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    event = one(cur, """
        SELECT id
        FROM task_events
        WHERE task_id=?
          AND event='REOPEN_REQUIRED'
        ORDER BY id DESC
        LIMIT 1
    """, (args.task,))

    assert event is not None

    print("A4 SYSTEM DID NOT REOPEN STATE".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A5
    # HUMAN REOPEN IS THE ONLY REOPEN PATH
    # ============================================================

    db = root / "A5_human_reopen.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A5_HUMAN_REOPEN",
        "N10_HUMAN"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["human_reopen"],
        db,
        args.task,
        "N10_HUMAN_A5"
    )

    expect_success(
        "A5 EXPLICIT HUMAN REOPEN => ACCEPTED",
        result
    )

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)

    assert task[2] == "OPEN"
    assert risk[1] == "OPEN"

    print("A5 HUMAN REOPEN => OPEN".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A6
    # TAMPERED EVIDENCE MUST BLOCK CLOSURE
    # ============================================================

    db = root / "A6_tampered_evidence.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, path = create_evidence(
        cur,
        args.task,
        "A6_TAMPER",
        "N10_HUMAN"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["human_reopen"],
        db,
        args.task,
        "N10_HUMAN_A6"
    )

    expect_success(
        "A6 HUMAN REOPEN BEFORE TAMPER",
        result
    )

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    path.write_text(
        "N10 ADVERSARIAL TAMPER\n",
        encoding="utf-8"
    )

    actual = sha256(path)

    stored = one(cur, """
        SELECT sha256
        FROM evidence
        WHERE id=?
    """, (evidence_id,))[0]

    assert actual != stored

    conn.close()

    result = run_gate(
        scripts["human_close"],
        db,
        args.task,
        "N10_HUMAN_A6"
    )

    expect_reject(
        "A6 TAMPERED EVIDENCE => CLOSURE REJECTED",
        result
    )

    # ============================================================
    # A7
    # CLOSURE WITHOUT CURRENT PASS MUST FAIL
    # ============================================================

    db = root / "A7_no_pass.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A7_NO_PASS",
        "N10_HUMAN"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["human_reopen"],
        db,
        args.task,
        "N10_HUMAN_A7"
    )

    expect_success(
        "A7 HUMAN REOPEN",
        result
    )

    result = run_gate(
        scripts["human_close"],
        db,
        args.task,
        "N10_HUMAN_A7"
    )

    expect_reject(
        "A7 CLOSURE WITHOUT CURRENT PASS => REJECTED",
        result
    )

    # ============================================================
    # A8
    # CURRENT PASS STILL REQUIRES EXPLICIT CLOSURE
    # ============================================================

    db = root / "A8_pass_requires_close.db"
    clone_db(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, _ = create_evidence(
        cur,
        args.task,
        "A8_PASS_REQUIRES_CLOSE",
        "N10_HUMAN"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        scripts["human_reopen"],
        db,
        args.task,
        "N10_HUMAN_A8"
    )

    expect_success(
        "A8 HUMAN REOPEN",
        result
    )

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence = one(cur, """
        SELECT path, sha256
        FROM evidence
        WHERE id=?
    """, (evidence_id,))

    assert sha256(evidence[0]) == evidence[1]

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
        args.task,
        evidence_id,
        "PASS",
        "N10_HUMAN_A8",
        "Current evidence PASS.",
        now()
    ))

    conn.commit()

    task, risk = state(cur, args.task)

    assert task[2] == "OPEN"
    assert risk[1] == "OPEN"

    print("A8 CURRENT PASS => STILL OPEN".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A9
    # ACTUAL HUMAN CLOSURE GATE
    # ============================================================

    result = run_gate(
        scripts["human_close"],
        db,
        args.task,
        "N10_HUMAN_A8"
    )

    expect_success(
        "A9 CURRENT PASS + HUMAN CLOSURE => ACCEPTED",
        result
    )

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    evidence = current_evidence(
        cur,
        args.task
    )

    verification = one(cur, """
        SELECT id, evidence_id, result
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
    """, (
        args.task,
        evidence[0]
    ))

    assert verification is not None
    assert verification[1] == evidence[0]

    closure = one(cur, """
        SELECT id, details
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_CLOSURE_CONFIRMED'
        ORDER BY id DESC
        LIMIT 1
    """, (args.task,))

    assert closure is not None
    assert f"Evidence #{evidence[0]}" in closure[1]
    assert f"Verification #{verification[0]}" in closure[1]

    print("A9 EXPLICIT HUMAN CLOSURE => CLOSED".ljust(55), "PASS")

    conn.close()

    # ============================================================
    # A10
    # FINAL FORENSIC INTEGRITY
    # ============================================================

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)

    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    events = cur.execute("""
        SELECT id, event, actor, details
        FROM task_events
        WHERE task_id=?
        ORDER BY id
    """, (args.task,)).fetchall()

    automatic_human_reopens = [
        e for e in events
        if e[1] == "HUMAN_REOPEN_CONFIRMED"
        and e[2] == "A18.OS"
    ]

    assert not automatic_human_reopens

    print("A10 FINAL FORENSIC STATE + ACTOR INTEGRITY".ljust(55), "PASS")

    print()
    print("=" * 72)
    print("N10.1 ADVERSARIAL REGRESSION: PASS")
    print("=" * 72)
    print()
    print("A1  New evidence does not auto-reopen       PASS")
    print("A2  Stale/no current PASS rejected          PASS")
    print("A3  PASS does not auto-close                 PASS")
    print("A4  System detection does not reopen        PASS")
    print("A5  Human reopen is explicit                 PASS")
    print("A6  Tampered evidence blocks closure        PASS")
    print("A7  Closure without current PASS rejected   PASS")
    print("A8  Current PASS leaves state OPEN           PASS")
    print("A9  Explicit human closure => CLOSED        PASS")
    print("A10 Final forensic/actor integrity           PASS")
    print()
    print("FINAL RISK :", risk[1])
    print("FINAL TASK :", task[2])
    print()
    print("A18.OS 2.3.5 N10.1 ADVERSARIAL GATE: PASS")
    print("=" * 72)

    conn.close()


if __name__ == "__main__":
    main()
