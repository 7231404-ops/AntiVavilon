#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
V5R="$ROOT/modules/a18_verification_core_v0_5_1"

echo "=================================================="
echo "   A18 VERIFICATION CORE RELEASE GATE v0.5.1"
echo "=================================================="

echo
echo "[1/7] UNIT TEST SUITE .................."

cd "$ROOT"
python -m pytest -q "$V5R/tests"

echo "[1/7] UNIT TEST SUITE .................. PASS"

echo
echo "[2/7] UNIQUE EVENT IDENTITY ..........."

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Контроль повторной проверки")
    task = Task("Проверить повторяемость", decision)

    evidence = Evidence(
        source="external",
        content="result=PASS",
        independent=True,
    )

    core = VerificationCore(db)

    results = [
        core.verify(decision, task, evidence)
        for _ in range(5)
    ]

    assert len(results) == 5

    audit_ids = [r.audit_id for r in results]

    assert audit_ids == [1, 2, 3, 4, 5]
    assert len(set(audit_ids)) == 5

    trail = AuditTrail(db)
    rows = trail.history()

    assert len(rows) == 5

    event_ids = [row[1] for row in rows]
    event_hashes = [row[8] for row in rows]

    assert len(set(event_ids)) == 5
    assert len(set(event_hashes)) == 5

print("5 IDENTICAL VERIFICATIONS: PASS")
print("5 UNIQUE EVENT IDS: PASS")
print("5 UNIQUE EVENT HASHES: PASS")
PY

echo "[2/7] UNIQUE EVENT IDENTITY ........... PASS"

echo
echo "[3/7] HISTORY / QUERY GATES ..........."

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    d = Decision("Решение A")
    t = Task("Задача A", d)
    e = Evidence(
        source="external",
        content="evidence-A",
        independent=True,
    )

    core = VerificationCore(db)

    for _ in range(5):
        core.verify(d, t, e)

    trail = AuditTrail(db)

    assert len(trail.history(limit=2)) == 2
    assert len(trail.by_decision(d.decision_hash)) == 5
    assert len(trail.by_task(t.task_hash)) == 5
    assert len(trail.by_evidence(e.content_hash)) == 5

print("HISTORY LIMIT: PASS")
print("BY DECISION: PASS")
print("BY TASK: PASS")
print("BY EVIDENCE: PASS")
PY

echo "[3/7] HISTORY / QUERY GATES ........... PASS"

echo
echo "[4/7] REOPEN PERSISTENCE .............."

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    d = Decision("Persistent decision")
    t = Task("Persistent task", d)
    e = Evidence(
        source="external",
        content="persistent evidence",
        independent=True,
    )

    VerificationCore(db).verify(d, t, e)
    VerificationCore(db).verify(d, t, e)
    VerificationCore(db).verify(d, t, e)

    reopened = AuditTrail(db)

    assert reopened.count() == 3
    assert len(reopened.history()) == 3
    assert reopened.latest()[0] == 3

print("REOPEN COUNT: PASS")
print("REOPEN HISTORY: PASS")
PY

echo "[4/7] REOPEN PERSISTENCE .............. PASS"

echo
echo "[5/7] EVENT HASH INTEGRITY ............"

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    d = Decision("Integrity decision")
    t = Task("Integrity task", d)
    e = Evidence(
        source="external",
        content="integrity=PASS",
        independent=True,
    )

    VerificationCore(db).verify(d, t, e)

    trail = AuditTrail(db)
    row = trail.latest()

    assert trail.verify_event_integrity(row)
    assert trail.verify_all_integrity()

    expected = AuditTrail.event_hash(
        row[1],
        row[2],
        row[3],
        row[4],
        Status(row[5]),
        bool(row[6]),
        row[7],
    )

    assert row[8] == expected

print("EVENT HASH INTEGRITY: PASS")
print("FULL AUDIT INTEGRITY: PASS")
PY

echo "[5/7] EVENT HASH INTEGRITY ............ PASS"

echo
echo "[6/7] RUNTIME SAFETY GATE ............."

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    d = Decision("Safety decision")
    t = Task("Safety task", d)

    core = VerificationCore(db)

    r1 = core.verify(d, t)

    assert r1.status == Status.UNVERIFIED
    assert r1.closed is False

    print("NO EVIDENCE: PASS")

    r2 = core.verify(
        d,
        t,
        Evidence(
            source="owner",
            content="claim only",
            independent=False,
        ),
    )

    assert r2.status == Status.REQUIRE_HUMAN_REVIEW
    assert r2.closed is False

    print("NON-INDEPENDENT EVIDENCE: PASS")

    r3 = core.verify(
        d,
        t,
        Evidence(
            source="external",
            content="independent result",
            independent=True,
        ),
    )

    assert r3.status == Status.VERIFIED
    assert r3.closed is True

    print("INDEPENDENT EVIDENCE: PASS")

    assert AuditTrail(db).count() == 3

print("RUNTIME SAFETY GATE: PASS")
PY

echo "[6/7] RUNTIME SAFETY GATE ............. PASS"

echo
echo "[7/7] FINAL MULTI-EVENT INTEGRITY ....."

python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Task,
    VerificationCore,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    d = Decision("Final audit decision")
    t = Task("Final audit task", d)

    core = VerificationCore(db)

    for i in range(10):
        core.verify(
            d,
            t,
            Evidence(
                source="external",
                content=f"result={i}",
                independent=True,
            ),
        )

    trail = AuditTrail(db)

    assert trail.count() == 10

    rows = trail.history(limit=100)

    assert len(rows) == 10

    event_ids = [row[1] for row in rows]
    event_hashes = [row[8] for row in rows]

    assert len(set(event_ids)) == 10
    assert len(set(event_hashes)) == 10

    assert trail.verify_all_integrity()

print("10 EVENTS: PASS")
print("10 UNIQUE EVENT IDS: PASS")
print("10 UNIQUE EVENT HASHES: PASS")
print("10-EVENT INTEGRITY: PASS")
PY

echo "[7/7] FINAL MULTI-EVENT INTEGRITY ..... PASS"

echo
echo "=================================================="
echo "   A18 VERIFICATION CORE v0.5.1"
echo "   RELEASE GATE: PASS (7/7)"
echo "   EVENT COLLISION DEFECT: FIXED"
echo "=================================================="
