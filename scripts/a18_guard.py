#!/usr/bin/env python3
"""CLI для управления Canonical Writer Guard."""
import sys, subprocess, os
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
os.chdir(PROJECT)

def status():
    print("=== GUARD STATUS ===")
    subprocess.run(["python3", "modules/a18_market_validation/authority/check_guard_integrity.py"])
    log = PROJECT / "modules/a18_market_validation/authority/canonical_writer_guard.jsonl"
    if log.exists():
        lines = log.read_text().strip().splitlines()
        print(f"Audit events: {len(lines)}")
        if lines:
            print("Last 3 events:")
            for line in lines[-3:]:
                print(f"  {line}")
    subprocess.run(["pgrep", "-af", "guard_watchdog.py"])

def dashboard():
    print("=" * 50)
    print("A18 GUARD DASHBOARD")
    print("=" * 50)
    subprocess.run(["python3", "modules/a18_market_validation/authority/check_guard_integrity.py"])
    log = PROJECT / "modules/a18_market_validation/authority/canonical_writer_guard.jsonl"
    if log.exists():
        lines = log.read_text().strip().splitlines()
        print(f"Total events: {len(lines)}")
        if lines:
            print("Last 2 events:")
            for line in lines[-2:]:
                print(f"  {line}")
    if os.system("pgrep -f guard_watchdog.py > /dev/null 2>&1") == 0:
        print("Watchdog: RUNNING")
    else:
        print("Watchdog: STOPPED")
    subprocess.run(["python3", "modules/a18_market_validation/commercial_ledger.py", "verify"])

def check():
    subprocess.run(["make", "all"])

def audit():
    subprocess.run(["python3", "scripts/view_audit.py"] + sys.argv[2:])

def restore():
    subprocess.run(["bash", "scripts/restore_guard_from_backup.sh"])

def new_release():
    if len(sys.argv) < 3:
        print("Usage: a18_guard new RELEASE_ID")
        return
    subprocess.run(["python3", "scripts/create_release.py", sys.argv[2]])

COMMANDS = {
    "status": status,
    "dashboard": dashboard,
    "check": check,
    "audit": audit,
    "restore": restore,
    "new": new_release,
}

if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
    print("Usage: a18_guard {status|dashboard|check|audit|restore|new}")
    sys.exit(1)

COMMANDS[sys.argv[1]]()
