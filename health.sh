#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SAM="$ROOT/governance/a18_sam_v4"

echo "========================================"
echo " A18.SYSTEMS HEALTH"
echo "========================================"
echo

check() {
    local name="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf "%-20s PASS\n" "$name"
    else
        printf "%-20s FAIL\n" "$name"
    fi
}

check "A18.SAM" \
    python3 "$SAM/audit_a18_sam_v5.py" "$SAM"

check "Checksums" \
    sha256sum -c "$SAM/SHA256SUMS"

check "Release script" \
    test -x "$SAM/release.sh"

check "CLI" \
    test -x "$ROOT/a18"

echo
echo "HEALTH CHECK COMPLETE"
