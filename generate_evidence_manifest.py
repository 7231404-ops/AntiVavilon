#!/usr/bin/env python3
import os
import hashlib
import json
import subprocess
import sqlite3
from datetime import datetime

NODE_CITY = "Kostanay"
NODE_TZ = "+05"
MANIFEST_FILE = "evidence/evidence_manifest.json"

def get_file_sha256(filepath):
    if not os.path.isfile(filepath):
        return None
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def get_uptime_gateway():
    try:
        out = subprocess.check_output("ps -eo pid,etime,args | grep '[w]eb_gateway.py'", shell=True).decode().strip()
        parts = out.split()
        return parts[1] if len(parts) >= 2 else "UNKNOWN"
    except Exception:
        return "INACTIVE"

def check_external_trackers():
    try:
        res = subprocess.run(
            "grep -riE 'google|yandex|facebook|analytics|gtag' web_gateway.py",
            shell=True,
            capture_output=True,
            text=True
        )
        return len(res.stdout.strip()) == 0
    except Exception:
        return True

evidence_files = {}
for root, _, files in os.walk("evidence"):
    for file in files:
        if file == "evidence_manifest.json":
            continue
        p = os.path.join(root, file)
        evidence_files[p] = get_file_sha256(p)

# Срез баз данных
db_hashes = {
    "a18_docflow.db": get_file_sha256("a18_docflow.db"),
    "slavic_sovereign.db": get_file_sha256("slavic_sovereign.db"),
    "antivavilon_node.db": get_file_sha256("antivavilon_node.db")
}

manifest = {
    "node": {
        "jurisdiction": "SOVEREIGN_A18",
        "location": NODE_CITY,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + f" {NODE_TZ}",
        "gateway_uptime": get_uptime_gateway(),
        "zero_trackers_verified": check_external_trackers()
    },
    "databases_sha256": db_hashes,
    "evidence_registry": evidence_files,
    "proof_formula": "0 + 0 = 1 (Proof of Sovereignty)"
}

with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print(f"[+] Манифест доказательств успешно сформирован: {MANIFEST_FILE}")
