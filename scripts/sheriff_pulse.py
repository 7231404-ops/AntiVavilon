#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import json
import sqlite3
import subprocess
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "tch20_v2" / "data" / "tch20_ledger.db"
BACKUP_DIR = BASE_DIR / "backups" / "treasury"

errors = []

def get_process_status(pattern):
    try:
        out = subprocess.check_output(["pgrep", "-f", pattern], stderr=subprocess.DEVNULL).decode().strip()
        pids = [p for p in out.split("\n") if p.strip()]
        return (True, pids[0]) if pids else (False, None)
    except subprocess.CalledProcessError:
        return (False, None)
    except Exception as e:
        errors.append(f"ProcCheck '{pattern}': {e}")
        return (False, None)

def get_battery_info():
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=3, stderr=subprocess.DEVNULL).decode()
        data = json.loads(out)
        pct = data.get("percentage", "?")
        st = data.get("status", "Unknown")
        return f"{pct}% ({st})"
    except Exception as e:
        errors.append(f"BatteryAPI: {e}")
        return "N/A"

def check_snapshot_integrity(filepath):
    if not filepath.exists() or filepath.stat().st_size == 0:
        return False, "Empty or missing file"
    try:
        subprocess.check_output(["tar", "-tzf", str(filepath)], stderr=subprocess.DEVNULL)
        return True, "Valid tar.gz"
    except Exception:
        return False, "CORRUPTED archive"

def generate_pulse():
    treasury_kzt = 0.0
    paid_count = 0
    closing_acts = 0

    if not DB_PATH.exists():
        errors.append(f"DB not found at {DB_PATH}")
    else:
        conn = None
        try:
            conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=5)
            c = conn.cursor()
            c.execute("SELECT COALESCE(SUM(amount_kzt), 0), COUNT(*) FROM orders WHERE stage IN ('PAID', 'PROVENANCE_VERIFIED')")
            row = c.fetchone()
            if row:
                treasury_kzt, paid_count = row[0], row[1]

            c.execute("SELECT COUNT(*) FROM closing_acts")
            act_row = c.fetchone()
            if act_row:
                closing_acts = act_row[0]
        except Exception as e:
            errors.append(f"LedgerDB: {e}")
        finally:
            if conn:
                conn.close()

    snap_status = "NOT FOUND!"
    try:
        snapshots = sorted(list(BACKUP_DIR.glob("tch20_treasury_snapshot_*.tar.gz")), key=os.path.getmtime, reverse=True)
        if snapshots:
            latest_snap = snapshots[0]
            is_valid, integ_msg = check_snapshot_integrity(latest_snap)
            age_min = int((datetime.now().timestamp() - os.path.getmtime(latest_snap)) / 60)
            status_flag = "OK" if is_valid else "[!] CORRUPT"
            snap_status = f"{status_flag} | {age_min}m ago | {integ_msg}"
    except Exception as e:
        errors.append(f"SnapshotScan: {e}")

    gw_ok, gw_pid = get_process_status("bot_showcase")
    poller_ok, poller_pid = get_process_status("telegram_remote.py")
    cron_ok, _ = get_process_status("crond")

    gw_str = f"UP (PID {gw_pid})" if gw_ok else "DOWN [x]"
    poller_str = f"UP (PID {poller_pid})" if poller_ok else "DOWN [x]"
    cron_str = "ACTIVE" if cron_ok else "STOPPED [x]"

    warn_block = ""
    if errors:
        warn_block = "-" * 54 + "\n  ⚠️ WARNINGS / DETECTED ERRORS:\n"
        for err in errors:
            warn_block += f"   • {err}\n"

    pulse_text = (
        "\n"
        + "=" * 54 + "\n"
        + "  🛡 TCH-20 SOVEREIGN NODE PULSE\n"
        + f"  Sync Time:       {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        + "-" * 54 + "\n"
        + f"  Kazna (Settled): {treasury_kzt:,.2f} KZT\n"
        + f"  Paid Orders:     {paid_count} (PAID/PROVENANCE)\n"
        + f"  Closing Acts:    {closing_acts}\n"
        + f"  Snapshot Check:  {snap_status}\n"
        + "-" * 54 + "\n"
        + f"  Ingress L1:      {gw_str}\n"
        + f"  Telegram Bot:    {poller_str}\n"
        + f"  CROND Daemon:    {cron_str}\n"
        + f"  Power/Battery:   {get_battery_info()}\n"
        + warn_block
        + "=" * 54 + "\n"
    )
    return pulse_text

if __name__ == "__main__":
    print(generate_pulse())
