#!/usr/bin/env python3
import os
import shutil
import gzip
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
BACKUP_DIR = os.path.join(BASE_DIR, ".backups")
MAX_BACKUPS = 168

def make_snapshot():
    if not os.path.exists(REPORT_FILE):
        return
    try:
        import json
        with open(REPORT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            facts_count = len(data.get("facts", []))
    except Exception as e:
        print(f"[!] Ошибка JSON: {e}")
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    snap_name = f"evidence_{ts}_facts{facts_count}.json.gz"
    snap_path = os.path.join(BACKUP_DIR, snap_name)
    
    with open(REPORT_FILE, "rb") as f_in:
        with gzip.open(snap_path, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    backups = sorted([f for f in os.listdir(BACKUP_DIR) if f.startswith("evidence_")])
    if len(backups) > MAX_BACKUPS:
        for old_b in backups[:-MAX_BACKUPS]:
            try:
                os.remove(os.path.join(BACKUP_DIR, old_b))
            except Exception:
                pass

if __name__ == "__main__":
    make_snapshot()
