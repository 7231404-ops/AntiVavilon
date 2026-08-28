#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
V4="$ROOT/modules/a18_verification_core_v0_4"

echo "=================================================="
echo "   A18 VERIFICATION CORE RELEASE GATE v0.4"
echo "=================================================="

echo
echo "[1/7] UNIT TEST SUITE .................."

(
    cd "$ROOT"
    python -m pytest -q \
        modules/a18_verification_core_v0_4/tests
)

echo "[1/7] UNIT TEST SUITE .................. PASS"

echo
echo "[2/7] PERSISTENT AUDIT TRAIL .........."

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    AuditTrail,
    Status,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Проверить производственный риск")
    task = Task("Проверить фактические показатели", decision)
    evidence = Evidence(
        source="independent_source",
        content="risk_score=0.12",
        independent=True,
    )

    result = VerificationCore(db).verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.VERIFIED
    assert result.closed is True
    assert result.audit_id == 1

    trail = AuditTrail(db)

    assert trail.count() == 1
    assert trail.latest()[0] == 1

print("AUDIT PERSISTENCE: PASS")
PY
)

echo "[2/7] PERSISTENT AUDIT TRAIL .......... PASS"

echo
echo "[3/7] REOPEN PERSISTENCE .............."

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Task,
    VerificationCore,
    AuditTrail,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Проверить состояние оборудования")
    task = Task("Получить фактические показатели", decision)

    core = VerificationCore(db)

    first = core.verify(decision, task)

    assert first.audit_id == 1

    reopened = AuditTrail(db)

    assert reopened.count() == 1
    assert reopened.latest()[0] == 1
    assert reopened.latest()[4] == "UNVERIFIED"

print("REOPEN PERSISTENCE: PASS")
PY
)

echo "[3/7] REOPEN PERSISTENCE .............. PASS"

echo
echo "[4/7] AUDIT EVENT IDENTITY ............"

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    AuditTrail,
    Status,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Проверить показатели")
    task = Task("Проверить данные", decision)

    e1 = Evidence(
        source="analytics",
        content="value=100",
        independent=True,
    )

    e2 = Evidence(
        source="analytics",
        content="value=101",
        independent=True,
    )

    core = VerificationCore(db)

    r1 = core.verify(decision, task, e1)
    r2 = core.verify(decision, task, e2)

    assert r1.status == Status.VERIFIED
    assert r2.status == Status.VERIFIED

    assert r1.evidence_hash != r2.evidence_hash
    assert r1.audit_id != r2.audit_id

    trail = AuditTrail(db)

    assert trail.count() == 2

    row1 = trail.latest()

    assert row1[7]

    event1 = AuditTrail.event_hash(
        r1.decision_hash,
        r1.task_hash,
        r1.evidence_hash,
        r1.status,
        r1.closed,
        r1.reason,
    )

    event2 = AuditTrail.event_hash(
        r2.decision_hash,
        r2.task_hash,
        r2.evidence_hash,
        r2.status,
        r2.closed,
        r2.reason,
    )

    assert event1 != event2

print("AUDIT EVENT IDENTITY: PASS")
print("TAMPER DIFFERENTIATION: PASS")
PY
)

echo "[4/7] AUDIT EVENT IDENTITY ............ PASS"

echo
echo "[5/7] FULL VERIFICATION CHAIN ........."

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    AuditTrail,
    Status,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision(
        "Увеличить рекламный бюджет"
    )

    task = Task(
        "Проверить CTR и лиды",
        decision,
    )

    evidence = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    result = VerificationCore(db).verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.VERIFIED
    assert result.closed is True

    assert result.decision_hash == decision.decision_hash
    assert result.task_hash == task.task_hash
    assert result.evidence_hash == evidence.content_hash
    assert result.audit_id == 1

    row = AuditTrail(db).latest()

    assert row[1] == decision.decision_hash
    assert row[2] == task.task_hash
    assert row[3] == evidence.content_hash
    assert row[4] == "VERIFIED"
    assert row[5] == 1

    print("Decision:", result.decision_hash)
    print("Task:", result.task_hash)
    print("Evidence:", result.evidence_hash)
    print("Audit ID:", result.audit_id)
    print("FULL CHAIN: PASS")
PY
)

echo "[5/7] FULL VERIFICATION CHAIN ......... PASS"

echo
echo "[6/7] RUNTIME SAFETY GATE ............."

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    AuditTrail,
    Status,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Проверить рекламу")
    task = Task("Проверить результат", decision)

    core = VerificationCore(db)

    # No evidence
    r1 = core.verify(decision, task)

    assert r1.status == Status.UNVERIFIED
    assert r1.closed is False
    assert r1.evidence_hash is None

    print("NO EVIDENCE: PASS")

    # Non-independent evidence
    r2 = core.verify(
        decision,
        task,
        Evidence(
            source="owner_statement",
            content="Кажется, всё работает",
            independent=False,
        ),
    )

    assert r2.status == Status.REQUIRE_HUMAN_REVIEW
    assert r2.closed is False
    assert r2.evidence_hash is not None

    print("NON-INDEPENDENT EVIDENCE: PASS")

    # Independent evidence
    r3 = core.verify(
        decision,
        task,
        Evidence(
            source="analytics",
            content="CTR=4.2%; leads=31",
            independent=True,
        ),
    )

    assert r3.status == Status.VERIFIED
    assert r3.closed is True
    assert r3.audit_id == 3

    print("INDEPENDENT EVIDENCE: PASS")

    assert AuditTrail(db).count() == 3

print("RUNTIME SAFETY GATE: PASS")
PY
)

echo "[6/7] RUNTIME SAFETY GATE ............. PASS"

echo
echo "[7/7] AUDIT REOPEN / INTEGRITY ........"

(
    cd "$ROOT"

    python - <<'PY'
import tempfile
from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    AuditTrail,
)

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "audit.db"

    decision = Decision("Контроль решения")
    task = Task("Проверить выполнение", decision)

    evidence = Evidence(
        source="external",
        content="result=PASS",
        independent=True,
    )

    result = VerificationCore(db).verify(
        decision,
        task,
        evidence,
    )

    trail = AuditTrail(db)
    row = trail.latest()

    expected_event_hash = AuditTrail.event_hash(
        row[1],
        row[2],
        row[3],
        __import__(
            "modules.a18_verification_core_v0_4.core",
            fromlist=["Status"]
        ).Status(row[4]),
        bool(row[5]),
        row[6],
    )

    assert row[7] == expected_event_hash

    reopened = AuditTrail(db)

    assert reopened.count() == 1
    assert reopened.latest()[7] == expected_event_hash

print("AUDIT EVENT HASH INTEGRITY: PASS")
print("REOPENED AUDIT INTEGRITY: PASS")
PY
)

echo "[7/7] AUDIT REOPEN / INTEGRITY ........ PASS"

echo
echo "=================================================="
echo "   A18 VERIFICATION CORE v0.4"
echo "   RELEASE GATE: PASS (7/7)"
echo "=================================================="

exit 0
