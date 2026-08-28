#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CORE_DIR="$ROOT/modules/a18_verification_core"

echo "=================================================="
echo "   A18 VERIFICATION CORE RELEASE GATE v0.1"
echo "=================================================="

echo "[1/3] Baseline integrity ............"

(
    cd "$ROOT"
    sha256sum -c \
        modules/a18_verification_core/baseline/v0.1.sha256
)

echo "[1/3] Baseline integrity ............ PASS"

echo
echo "[2/3] Test suite ...................."

(
    cd "$ROOT"
    python -m pytest -q modules/a18_verification_core/tests
)

echo "[2/3] Test suite .................... PASS"

echo
echo "[3/3] Runtime verification .........."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core.core import (
    Claim,
    Evidence,
    Status,
    VerificationCore,
)

core = VerificationCore()

evidence = Evidence(
    source="runtime_smoke_test",
    content="A18 Verification Core runtime evidence",
    independent=True,
)

claim = Claim(
    "Verification Core работает",
    evidence,
)

result = core.verify(claim)

assert result.status == Status.VERIFIED
assert result.closed is True
assert result.evidence_hash == evidence.content_hash

print("Runtime verification: PASS")
print("Status:", result.status.value)
print("Closed:", result.closed)
print("Evidence SHA256:", result.evidence_hash)
PY
)

echo "[3/3] Runtime verification .......... PASS"

echo
echo "=================================================="
echo "   A18 VERIFICATION CORE v0.1"
echo "   RELEASE GATE: PASS (3/3)"
echo "=================================================="

exit 0
