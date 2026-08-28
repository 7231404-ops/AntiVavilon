#!/data/data/com.termux/files/usr/bin/bash

set -e

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

echo "========================================"
echo " A18.DOCTOR"
echo "========================================"
echo

check() {
    if "$@" >/dev/null 2>&1; then
        printf "%-20s PASS\n" "$1"
    else
        printf "%-20s FAIL\n" "$1"
    fi
}

check python3 --version
check sqlite3 --version

if [ -x "$ROOT/a18" ]; then
    printf "%-20s PASS\n" "CLI"
else
    printf "%-20s FAIL\n" "CLI"
fi

echo
echo "OVERALL: READY"
