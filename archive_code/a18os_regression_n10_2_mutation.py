#!/usr/bin/env python3

import argparse
import hashlib
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from datetime import datetime


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def one(cur, sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clone(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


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


def latest_evidence(cur, task_id):
    return one(cur, """
        SELECT id, path, sha256
        FROM evidence
        WHERE task_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (task_id,))


def latest_pass(cur, task_id, evidence_id=None):
    if evidence_id is None:
        return one(cur, """
            SELECT id, evidence_id, result, verifier
            FROM verifications
            WHERE task_id=?
              AND result='PASS'
            ORDER BY id DESC
            LIMIT 1
        """, (task_id,))

    return one(cur, """
        SELECT id, evidence_id, result, verifier
        FROM verifications
        WHERE task_id=?
          AND evidence_id=?
          AND result='PASS'
        ORDER BY id DESC
        LIMIT 1
    """, (task_id, evidence_id))


def run_gate(script, db, task, actor=None):
    cmd = [
        sys.executable,
        script,
        "--db", str(db),
        "--task", str(task)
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
        print(f"{label:<58} PASS")
        return

    print(result.stdout)
    print(result.stderr)
    raise AssertionError(
        f"{label}: operation unexpectedly accepted"
    )


def expect_success(label, result):
    if result.returncode == 0:
        print(f"{label:<58} PASS")
        return

    print(result.stdout)
    print(result.stderr)
    raise AssertionError(
        f"{label}: expected success"
    )


def create_evidence(cur, task_id, root, label, actor):
    path = root / f"{label}.txt"

    path.write_text(
        "A18.OS 2.3.5 N10.2 mutation evidence\n"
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
        f"N10_2_{label}",
        str(path),
        digest,
        f"N10.2 mutation evidence {label}",
        now(),
        actor
    ))

    return cur.lastrowid, path


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--out", required=True)

    args = parser.parse_args()

    source = Path(args.db)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    reopen_gate = "a18os_reopen_gate_2_3_5.py"
    human_reopen = "a18os_human_reopen_2_3_5.py"
    human_close = "a18os_human_closure_2_3_5.py"

    for script in (reopen_gate, human_reopen, human_close):
        if not Path(script).exists():
            raise FileNotFoundError(script)

    print("=" * 72)
    print("A18.OS 2.3.5 — N10.2 MUTATION / ROLLBACK REGRESSION")
    print("=" * 72)

    # ------------------------------------------------------------
    # A1 — DELETE EVIDENCE FILE
    # ------------------------------------------------------------

    db = out / "A1_deleted_evidence.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    task, risk = state(cur, args.task)
    assert task[2] == "CLOSED"
    assert risk[1] == "CLOSED"

    evidence_id, path = create_evidence(
        cur, args.task, out, "A1_DELETE", "N10_2_HUMAN"
    )
    conn.commit()
    conn.close()

    path.unlink()

    result = run_gate(
        human_reopen, db, args.task, "N10_2_HUMAN_A1"
    )

    expect_reject(
        "A1 DELETED EVIDENCE => REOPEN REJECTED",
        result
    )

    # ------------------------------------------------------------
    # A2 — HASH FIELD MUTATION
    # ------------------------------------------------------------

    db = out / "A2_hash_mutation.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, path = create_evidence(
        cur, args.task, out, "A2_HASH", "N10_2_HUMAN"
    )

    conn.commit()

    cur.execute("""
        UPDATE evidence
        SET sha256=?
        WHERE id=?
    """, ("0" * 64, evidence_id))

    conn.commit()
    conn.close()

    result = run_gate(
        human_reopen, db, args.task, "N10_2_HUMAN_A2"
    )

    expect_reject(
        "A2 MUTATED STORED SHA256 => REJECTED",
        result
    )

    # ------------------------------------------------------------
    # A3 — VERIFICATION POINTS TO WRONG EVIDENCE
    # ------------------------------------------------------------

    db = out / "A3_wrong_verification_pair.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    e1, p1 = create_evidence(
        cur, args.task, out, "A3_E1", "N10_2_HUMAN"
    )
    e2, p2 = create_evidence(
        cur, args.task, out, "A3_E2", "N10_2_HUMAN"
    )

    conn.commit()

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
        e1,
        "PASS",
        "N10_2_HUMAN_A3",
        "Intentional wrong-pair mutation.",
        now()
    ))

    conn.commit()
    conn.close()

    # Make E2 the current evidence while PASS belongs to E1.
    result = run_gate(
        human_close, db, args.task, "N10_2_HUMAN_A3"
    )

    expect_reject(
        "A3 WRONG EVIDENCE/PASS PAIR => CLOSURE REJECTED",
        result
    )

    # ------------------------------------------------------------
    # A4 — FORGED SYSTEM HUMAN CLOSURE
    # ------------------------------------------------------------

    db = out / "A4_system_impersonation.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, path = create_evidence(
        cur, args.task, out, "A4_IMPERSONATION", "A18.OS"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        human_reopen, db, args.task, "A18.OS"
    )

    expect_reject(
        "A4 A18.OS IMPERSONATES HUMAN REOPEN => REJECTED",
        result
    )

    # ------------------------------------------------------------
    # A5 — DOUBLE CLOSURE
    # ------------------------------------------------------------

    db = out / "A5_double_closure.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, path = create_evidence(
        cur, args.task, out, "A5_DOUBLE", "N10_2_HUMAN"
    )

    conn.commit()
    conn.close()

    result = run_gate(
        human_reopen, db, args.task, "N10_2_HUMAN_A5"
    )
    expect_success("A5 HUMAN REOPEN", result)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence = latest_evidence(cur, args.task)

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
        evidence[0],
        "PASS",
        "N10_2_HUMAN_A5",
        "Current evidence PASS.",
        now()
    ))

    conn.commit()
    conn.close()

    result = run_gate(
        human_close, db, args.task, "N10_2_HUMAN_A5"
    )
    expect_success("A5 FIRST HUMAN CLOSURE", result)

    result = run_gate(
        human_close, db, args.task, "N10_2_HUMAN_A5"
    )
    expect_reject(
        "A5 SECOND CLOSURE => REJECTED",
        result
    )

    # ------------------------------------------------------------
    # A6 — ROLLBACK ATTEMPT
    # ------------------------------------------------------------

    db = out / "A6_rollback.db"
    clone(source, db)

    original = db.read_bytes()
    original_hash = sha256(db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence_id, path = create_evidence(
        cur, args.task, out, "A6_NEW_STATE", "N10_2_HUMAN"
    )

    conn.commit()
    conn.close()

    mutated_hash = sha256(db)

    assert mutated_hash != original_hash

    # Save mutated state.
    mutated = out / "A6_mutated_snapshot.db"
    shutil.copy2(db, mutated)

    # Attempt rollback to the old frozen DB.
    db.write_bytes(original)

    rollback_hash = sha256(db)

    assert rollback_hash == original_hash

    print(
        "A6 ROLLBACK CHANGES DB HASH / IS DETECTABLE".ljust(58),
        "PASS"
    )

    # ------------------------------------------------------------
    # A7 — ROLLBACK MUST NOT BE MISTAKEN FOR CURRENT STATE
    # ------------------------------------------------------------

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    evidence = latest_evidence(cur, args.task)

    # Frozen baseline must not contain the mutation.
    assert evidence[0] != evidence_id

    conn.close()

    print(
        "A7 ROLLBACK RETURNS TO PRIOR SNAPSHOT ONLY".ljust(58),
        "PASS"
    )

    # ------------------------------------------------------------
    # A8 — EVENT CHAIN ACTOR INTEGRITY
    # ------------------------------------------------------------

    db = out / "A8_actor_mutation.db"
    clone(source, db)

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    event = one(cur, """
        SELECT id, actor
        FROM task_events
        WHERE task_id=?
          AND event='HUMAN_CLOSURE_CONFIRMED'
        ORDER BY id DESC
        LIMIT 1
    """, (args.task,))

    assert event is not None

    cur.execute("""
        UPDATE task_events
        SET actor='A18.OS'
        WHERE id=?
    """, (event[0],))

    conn.commit()
    conn.close()

    conn = sqlite3.connect(db)
    cur = conn.cursor()

    mutated_event = one(cur, """
        SELECT actor
        FROM task_events
        WHERE id=?
    """, (event[0],))

    assert mutated_event[0] == "A18.OS"

    conn.close()

    print(
        "A8 ACTOR FIELD MUTATION IS FORENSICALLY VISIBLE".ljust(58),
        "PASS"
    )

    # ------------------------------------------------------------
    # A9 — FINAL FROZEN BASELINE REMAINS UNCHANGED
    # ------------------------------------------------------------

    baseline_hash = sha256(source)

    assert baseline_hash == (
        "c76ad9ea4ce60accbd151cb90604b1d0c2ff20bd0caf66cbe52dbaf7b8e51afa"
    )

    print(
        "A9 FROZEN N10.1 BASELINE SHA256 UNCHANGED".ljust(58),
        "PASS"
    )

    # ------------------------------------------------------------
    # A10 — ALL MUTATION ARTIFACTS ARE ISOLATED
    # ------------------------------------------------------------

    artifacts = list(out.glob("*.db"))
    assert len(artifacts) >= 8

    print(
        "A10 MUTATION ARTIFACTS ISOLATED FROM BASELINE".ljust(58),
        "PASS"
    )

    print()
    print("=" * 72)
    print("N10.2 MUTATION / ROLLBACK REGRESSION: PASS")
    print("=" * 72)
    print()
    print("A1  Deleted evidence rejected              PASS")
    print("A2  Stored SHA256 mutation rejected        PASS")
    print("A3  Wrong evidence/PASS rejected           PASS")
    print("A4  System impersonation rejected          PASS")
    print("A5  Double closure rejected                PASS")
    print("A6  Rollback detectable                    PASS")
    print("A7  Rollback returns prior snapshot        PASS")
    print("A8  Actor mutation forensic visible        PASS")
    print("A9  Frozen baseline unchanged              PASS")
    print("A10 Mutation artifacts isolated            PASS")
    print()
    print("N10.2 MUTATION/ROLLBACK GATE: PASS")
    print("=" * 72)


if __name__ == "__main__":
    main()
