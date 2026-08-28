#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
MODULES="$ROOT/modules"

echo "========================================"
echo " A18.SYSTEMS REGISTRY"
echo "========================================"
echo

count=0

find "$MODULES" -name manifest.json | sort | while read -r manifest; do
    python3 - "$manifest" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    m = json.load(f)

print(f"ID      : {m.get('id','-')}")
print(f"Name    : {m.get('name','-')}")
print(f"Version : {m.get('version','-')}")
print(f"Status  : {m.get('status','-')}")
print()
PY
done

count=$(find "$MODULES" -name manifest.json | wc -l)

echo "Modules: $count"
