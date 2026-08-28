#!/usr/bin/env python3

import json
import sys
from pathlib import Path

base = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

required = [
    "VERSION",
    "A18_SAM_MANIFEST.json",
    "install.sh",
    "README.md",
    "A18_SAM_CONSTITUTION.md",
    "docs",
    "templates",
]

errors = []

for item in required:
    if not (base / item).exists():
        errors.append(f"missing: {item}")

manifest = base / "A18_SAM_MANIFEST.json"
if manifest.exists():
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if data.get("architecture") != "FROZEN":
            errors.append("manifest.architecture != FROZEN")
        if data.get("status") != "READY":
            errors.append("manifest.status != READY")
    except Exception as e:
        errors.append(f"manifest parse error: {e}")

version = base / "VERSION"
if version.exists():
    txt = version.read_text(encoding="utf-8")
    for token in ("A18.SAM", "STATUS=READY", "ARCHITECTURE=FROZEN"):
        if token not in txt:
            errors.append(f"VERSION missing: {token}")

if errors:
    print("AUDIT: FAIL")
    for e in errors:
        print("-", e)
    raise SystemExit(1)


constitution = base / "A18_SAM_CONSTITUTION.md"
if constitution.exists():
    c = constitution.read_text(encoding="utf-8")
    for token in (
        "A18.SAM",
        "STATUS=READY",
        "ARCHITECTURE=FROZEN",
    ):
        if token not in c:
            errors.append(f"CONSTITUTION missing: {token}")

print("AUDIT: PASS")
