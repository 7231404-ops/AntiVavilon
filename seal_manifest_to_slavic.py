#!/usr/bin/env python3
import sqlite3
import hashlib
import json
import os

MANIFEST_FILE = "evidence/evidence_manifest.json"
DB_FILE = "slavic_sovereign.db"

if not os.path.exists(MANIFEST_FILE):
    print("[-] Манифест не найден.")
    exit(1)

with open(MANIFEST_FILE, "rb") as f:
    manifest_bytes = f.read()
    manifest_hash = hashlib.sha256(manifest_bytes).hexdigest()

manifest_data = json.loads(manifest_bytes.decode('utf-8'))

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS sovereign_evidence_seals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manifest_hash TEXT UNIQUE NOT NULL,
    artifacts_count INTEGER NOT NULL,
    gateway_uptime TEXT NOT NULL,
    sealed_at TEXT NOT NULL,
    formula TEXT NOT NULL
);
""")

cur.execute("""
INSERT OR REPLACE INTO sovereign_evidence_seals 
(manifest_hash, artifacts_count, gateway_uptime, sealed_at, formula)
VALUES (?, ?, ?, ?, ?);
""", (
    manifest_hash,
    len(manifest_data.get("evidence_registry", {})),
    manifest_data["node"]["gateway_uptime"],
    manifest_data["node"]["timestamp"],
    manifest_data["proof_formula"]
))

conn.commit()
conn.close()
print(f"[+] Манифест опечатан в {DB_FILE} с хэшем: {manifest_hash[:16]}... (SHA256)")
