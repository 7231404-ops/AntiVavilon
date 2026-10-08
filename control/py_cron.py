#!/usr/bin/env python3
import os, subprocess, time
from datetime import datetime

import sys


BASE = os.path.expanduser("~/AntiVavilon")
LOGS = os.path.join(BASE, "logs")
os.makedirs(LOGS, exist_ok=True)

# (minute, hour, command)
JOBS = [
    ("*/5",  "*",    f"{BASE}/control/radio_autoheal.sh"),
    ("0",    "*",    f"{BASE}/control/cron_heartbeat.sh"),
    ("0",    "0,8,16", f"python3 {BASE}/scripts/node_tri_report.py"),
    ("15",   "3",    f"{BASE}/control/backup_cold_vault.sh"),
    ("0",    "3,15", f"python3 {BASE}/a18_disk_guard.py"),
]

def match(field, value):
    if field == "*": return True
    if field.startswith("*/"): return value % int(field[2:]) == 0
    if "," in field: return value in [int(x) for x in field.split(",")]
    return int(field) == value

last = {}
while True:
    now = datetime.now()
    minute_key = now.strftime("%Y%m%d%H%M")
    for i, (m, h, cmd) in enumerate(JOBS):
        if (i, minute_key) in last: continue
        if match(m, now.minute) and match(h, now.hour):
            try:
                log = open(os.path.join(LOGS, "py_cron.log"), "a")
                log.write(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] exec: {cmd}\n")
                log.flush()
                subprocess.Popen(cmd, shell=True, cwd=BASE,
                    stdout=log, stderr=subprocess.STDOUT)
            except Exception as e:
                with open(os.path.join(LOGS, "py_cron.log"), "a") as f:
                    f.write(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] ERR: {e}\n")
            last[(i, minute_key)] = True
    time.sleep(20)
