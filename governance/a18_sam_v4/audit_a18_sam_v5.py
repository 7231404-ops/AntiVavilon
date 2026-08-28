#!/usr/bin/env python3

import json
import sys
from pathlib import Path

if len(sys.argv) != 2:
    print("Usage: audit_a18_sam_v5.py <directory>")
    sys.exit(2)

base = Path(sys.argv[1])

results = []


def ok(name):
    results.append((True, name))


def fail(name):
    results.append((False, name))


required_files = [
    "VERSION",
    "README.md",
    "A18_SAM_MANIFEST.json",
    "A18_SAM_CONSTITUTION.md",
    "A18_SAM_PROTOCOL.md",
    "A18_SAM_MODES.json",
    "install.sh",
]

required_dirs = [
    "docs",
    "templates",
]


def check_required_files():
    missing = False
    for name in required_files:
        if not (base / name).exists():
            fail(f"Missing file: {name}")
            missing = True
    if not missing:
        ok("Required files")


def check_directories():
    missing = False
    for name in required_dirs:
        if not (base / name).is_dir():
            fail(f"Missing directory: {name}")
            missing = True
    if not missing:
        ok("Directories")


def check_version():
    txt = (base / "VERSION").read_text(encoding="utf-8")
    tokens = [
        "A18.SAM",
        "STATUS=READY",
        "ARCHITECTURE=FROZEN",
    ]
    bad = [t for t in tokens if t not in txt]
    if bad:
        fail("VERSION")
    else:
        ok("VERSION")


def check_manifest():
    try:
        data = json.loads(
            (base / "A18_SAM_MANIFEST.json").read_text(
                encoding="utf-8"
            )
        )
    except Exception:
        fail("MANIFEST")
        return

    if (
        data.get("status") == "READY"
        and data.get("architecture") == "FROZEN"
    ):
        ok("MANIFEST")
    else:
        fail("MANIFEST")


def check_document(filename, title):
    txt = (base / filename).read_text(encoding="utf-8")
    if (
        "STATUS=READY" in txt
        and "A18.SAM" in txt
    ):
        ok(title)
    else:
        fail(title)


def check_modes():
    try:
        data = json.loads(
            (base / "A18_SAM_MODES.json").read_text(
                encoding="utf-8"
            )
        )
    except Exception:
        fail("MODES")
        return

    modes = data.get("modes", {})
    required = {
        "manual",
        "assist",
        "auto_safe",
    }

    if required.issubset(modes):
        ok("MODES")
    else:
        fail("MODES")


check_required_files()
check_directories()
check_version()
check_manifest()
check_document(
    "A18_SAM_CONSTITUTION.md",
    "CONSTITUTION",
)
check_document(
    "A18_SAM_PROTOCOL.md",
    "PROTOCOL",
)
check_modes()

print()

failed = False

for status, name in results:
    if status:
        print(f"[PASS] {name}")
    else:
        failed = True
        print(f"[FAIL] {name}")

print()

if failed:
    print("RESULT: FAIL")
    sys.exit(1)

print("RESULT: PASS")
