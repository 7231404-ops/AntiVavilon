#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
V2="$ROOT/modules/a18_verification_core_v0_2"

echo "=================================================="
echo "   A18 VERIFICATION CORE RELEASE GATE v0.2"
echo "=================================================="

echo
echo "[1/5] BASELINE INTEGRITY ..............."

(
    cd "$ROOT"
    sha256sum -c \
        modules/a18_verification_core_v0_2/baseline/v0.2.sha256
)

echo "[1/5] BASELINE INTEGRITY ............... PASS"

echo
echo "[2/5] UNIT TEST SUITE .................."

(
    cd "$ROOT"
    python -m pytest -q \
        modules/a18_verification_core_v0_2/tests
)

echo "[2/5] UNIT TEST SUITE .................. PASS"

echo
echo "[3/5] INDEPENDENT REPRODUCIBILITY ......"

(
    cd "$ROOT"

    RUN1="$(python \
        modules/a18_verification_core_v0_2/repro_run.py \
        'CTR=4.2%; leads=31')"

    RUN2="$(python \
        modules/a18_verification_core_v0_2/repro_run.py \
        'CTR=4.2%; leads=31')"

    test -n "$RUN1"
    test -n "$RUN2"

    echo "RUN #1:"
    echo "$RUN1"

    echo
    echo "RUN #2:"
    echo "$RUN2"

    test "$RUN1" = "$RUN2"

    echo
    echo "REPRODUCIBILITY: PASS"
)

echo "[3/5] INDEPENDENT REPRODUCIBILITY ...... PASS"

echo
echo "[4/5] EVIDENCE IDENTITY / TAMPER GATE .."

(
    cd "$ROOT"

    RUN1="$(python \
        modules/a18_verification_core_v0_2/repro_run.py \
        'CTR=4.2%; leads=31')"

    RUN2="$(python \
        modules/a18_verification_core_v0_2/repro_run.py \
        'CTR=4.2%; leads=32')"

    HASH1="$(
        printf '%s' "$RUN1" |
        python -c \
        'import sys,json; print(json.load(sys.stdin)["evidence_hash"])'
    )"

    HASH2="$(
        printf '%s' "$RUN2" |
        python -c \
        'import sys,json; print(json.load(sys.stdin)["evidence_hash"])'
    )"

    echo "ORIGINAL HASH: $HASH1"
    echo "MODIFIED HASH: $HASH2"

    test "$HASH1" != "$HASH2"

    echo "IDENTITY CHANGE: PASS"
)

echo "[4/5] EVIDENCE IDENTITY / TAMPER GATE .. PASS"

echo
echo "[5/5] RUNTIME SAFETY GATE .............."

(
    cd "$ROOT"

    python - <<'PY'
from modules.a18_verification_core_v0_2.core import (
    Claim,
    Evidence,
    Status,
    VerificationCore,
)

core = VerificationCore()

# No evidence
result = core.verify(
    Claim("Реклама работает")
)

assert result.status == Status.UNVERIFIED
assert result.closed is False
assert result.evidence_hash is None

# Non-independent evidence
result = core.verify(
    Claim(
        "Реклама работает",
        Evidence(
            source="owner_statement",
            content="По моему мнению всё хорошо",
            independent=False,
        ),
    )
)

assert result.status == Status.REQUIRE_HUMAN_REVIEW
assert result.closed is False
assert result.evidence_hash is not None

# Independently verifiable evidence
evidence = Evidence(
    source="analytics",
    content="CTR=4.2%; leads=31",
    independent=True,
)

result = core.verify(
    Claim("Реклама работает", evidence)
)

assert result.status == Status.VERIFIED
assert result.closed is True
assert result.evidence_hash == evidence.content_hash

print("NO EVIDENCE: PASS")
print("NON-INDEPENDENT EVIDENCE: PASS")
print("INDEPENDENT EVIDENCE: PASS")
print("RUNTIME SAFETY GATE: PASS")
PY
)

echo "[5/5] RUNTIME SAFETY GATE .............. PASS"

echo
echo "=================================================="
echo "   A18 VERIFICATION CORE v0.2"
echo "   RELEASE GATE: PASS (5/5)"
echo "=================================================="

exit 0
