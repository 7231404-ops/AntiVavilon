#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
V3="$ROOT/modules/a18_verification_core_v0_3"

echo "=================================================="
echo "   A18 VERIFICATION CORE RELEASE GATE v0.3"
echo "=================================================="

echo
echo "[1/6] UNIT TEST SUITE .................."

(
    cd "$ROOT"
    python -m pytest -q \
        modules/a18_verification_core_v0_3/tests
)

echo "[1/6] UNIT TEST SUITE .................. PASS"

echo
echo "[2/6] DECISION REPRODUCIBILITY ........"

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_3.core import Decision

d1 = Decision("Увеличить рекламный бюджет")
d2 = Decision("Увеличить рекламный бюджет")

assert d1.decision_hash == d2.decision_hash

print("DECISION REPRODUCIBILITY: PASS")
print("Decision SHA256:", d1.decision_hash)
PY
)

echo "[2/6] DECISION REPRODUCIBILITY ........ PASS"

echo
echo "[3/6] TASK BINDING / IDENTITY GATE ...."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_3.core import (
    Decision,
    Task,
)

d1 = Decision("Увеличить рекламный бюджет")
d2 = Decision("Снизить рекламный бюджет")

t1 = Task("Проверить CTR и лиды", d1)
t2 = Task("Проверить CTR и лиды", d2)

assert t1.task_hash != t2.task_hash

assert t1.decision.decision_hash == d1.decision_hash
assert t2.decision.decision_hash == d2.decision_hash

print("TASK BINDING: PASS")
print("TASK IDENTITY CHANGE: PASS")
print("Task #1 SHA256:", t1.task_hash)
print("Task #2 SHA256:", t2.task_hash)
PY
)

echo "[3/6] TASK BINDING / IDENTITY GATE .... PASS"

echo
echo "[4/6] EVIDENCE IDENTITY / TAMPER GATE .."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_3.core import (
    Decision,
    Evidence,
    Task,
    VerificationCore,
    Status,
)

decision = Decision("Увеличить рекламный бюджет")
task = Task("Проверить CTR и лиды", decision)

e1 = Evidence(
    source="analytics",
    content="CTR=4.2%; leads=31",
    independent=True,
)

e2 = Evidence(
    source="analytics",
    content="CTR=4.2%; leads=32",
    independent=True,
)

r1 = VerificationCore().verify(decision, task, e1)
r2 = VerificationCore().verify(decision, task, e2)

assert r1.status == Status.VERIFIED
assert r2.status == Status.VERIFIED
assert r1.evidence_hash != r2.evidence_hash

print("ORIGINAL EVIDENCE:", r1.evidence_hash)
print("MODIFIED EVIDENCE:", r2.evidence_hash)
print("EVIDENCE IDENTITY CHANGE: PASS")
PY
)

echo "[4/6] EVIDENCE IDENTITY / TAMPER GATE .. PASS"

echo
echo "[5/6] DECISION-TASK-EVIDENCE CHAIN ....."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_3.core import (
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)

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

result = VerificationCore().verify(
    decision,
    task,
    evidence,
)

assert result.status == Status.VERIFIED
assert result.closed is True

assert result.decision_hash == decision.decision_hash
assert result.task_hash == task.task_hash
assert result.evidence_hash == evidence.content_hash

print("Decision:", result.decision_hash)
print("Task:", result.task_hash)
print("Evidence:", result.evidence_hash)
print("FULL CHAIN: PASS")
PY
)

echo "[5/6] DECISION-TASK-EVIDENCE CHAIN ..... PASS"

echo
echo "[6/6] RUNTIME SAFETY GATE .............."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_3.core import (
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)

core = VerificationCore()

decision = Decision("Увеличить рекламный бюджет")
task = Task("Проверить CTR и лиды", decision)

# No evidence
result = core.verify(
    decision,
    task,
)

assert result.status == Status.UNVERIFIED
assert result.closed is False
assert result.evidence_hash is None

print("NO EVIDENCE: PASS")

# Non-independent evidence
result = core.verify(
    decision,
    task,
    Evidence(
        source="owner_statement",
        content="Кажется, реклама работает",
        independent=False,
    ),
)

assert result.status == Status.REQUIRE_HUMAN_REVIEW
assert result.closed is False
assert result.evidence_hash is not None

print("NON-INDEPENDENT EVIDENCE: PASS")

# Independent evidence
result = core.verify(
    decision,
    task,
    Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    ),
)

assert result.status == Status.VERIFIED
assert result.closed is True

print("INDEPENDENT EVIDENCE: PASS")
print("RUNTIME SAFETY GATE: PASS")
PY
)

echo "[6/6] RUNTIME SAFETY GATE .............. PASS"

echo
echo "=================================================="
echo "   A18 VERIFICATION CORE v0.3"
echo "   RELEASE GATE: PASS (6/6)"
echo "=================================================="

exit 0
