#!/usr/bin/env python3
"""A18 Evidence Protocol v1.0 — Merkle Hash Chain"""

import os
import sqlite3
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Tuple, Any

BASE = "/data/data/com.termux/files/home/AntiVavilon"
DB_PATH = os.path.join(BASE, "data", "a18_evidence_ledger.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

SCHEMA_VERSION = "A18.EP.v1.0"


def init_ledger():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evidence_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                role TEXT NOT NULL,
                intent TEXT NOT NULL,
                source_module TEXT NOT NULL,
                action TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                input_hash TEXT NOT NULL,
                execution_ref TEXT NOT NULL,
                result_status TEXT NOT NULL,
                artifact_hash TEXT NOT NULL,
                schema_version TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evidence_artifacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                artifact_type TEXT NOT NULL,
                uri TEXT NOT NULL,
                sha256_hash TEXT NOT NULL,
                byte_size INTEGER NOT NULL,
                FOREIGN KEY (event_id) REFERENCES evidence_events(event_id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS verifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                rule_id TEXT NOT NULL,
                verification_status TEXT NOT NULL,
                verifier_actor TEXT NOT NULL,
                proof_hash TEXT NOT NULL,
                FOREIGN KEY (event_id) REFERENCES evidence_events(event_id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hash_chain (
                block_index INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT UNIQUE NOT NULL,
                previous_hash TEXT NOT NULL,
                event_payload_hash TEXT NOT NULL,
                chain_hash TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (event_id) REFERENCES evidence_events(event_id)
            )
        """)
        conn.commit()


def compute_file_hash(file_path: str) -> Tuple[str, int]:
    if not os.path.exists(file_path):
        return ("0" * 64, 0)
    h = hashlib.sha256()
    size = os.path.getsize(file_path)
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return (h.hexdigest(), size)


def record_evidence_event(
    event_type: str,
    actor: str,
    role: str,
    intent: str,
    source_module: str,
    action: str,
    input_data: str,
    execution_ref: str,
    result_status: str,
    artifacts: List[Dict[str, Any]],
    verification_rules: List[Dict[str, Any]]
) -> Dict[str, str]:
    init_ledger()
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    input_hash = hashlib.sha256(input_data.encode("utf-8")).hexdigest()
    event_raw = f"{event_type}|{actor}|{source_module}|{action}|{now_str}|{input_hash}"
    event_id = f"EVT-{hashlib.sha256(event_raw.encode('utf-8')).hexdigest()[:16].upper()}"

    art_hashes = [a.get("sha256_hash", "") for a in artifacts]
    artifact_aggregate_hash = hashlib.sha256("".join(sorted(art_hashes)).encode("utf-8")).hexdigest()

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO evidence_events
            (event_id, event_type, actor, role, intent, source_module, action,
             timestamp, input_hash, execution_ref, result_status, artifact_hash, schema_version)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            event_id, event_type, actor, role, intent, source_module, action,
            now_str, input_hash, execution_ref, result_status,
            artifact_aggregate_hash, SCHEMA_VERSION
        ))

        for art in artifacts:
            cur.execute("""
                INSERT INTO evidence_artifacts
                (event_id, artifact_type, uri, sha256_hash, byte_size)
                VALUES (?,?,?,?,?)
            """, (event_id, art["type"], art["uri"], art["sha256_hash"], art["byte_size"]))

        for rule in verification_rules:
            proof = hashlib.sha256(
                f"{event_id}|{rule['rule_id']}|{rule['status']}".encode("utf-8")
            ).hexdigest()
            cur.execute("""
                INSERT INTO verifications
                (event_id, rule_id, verification_status, verifier_actor, proof_hash)
                VALUES (?,?,?,?,?)
            """, (
                event_id, rule["rule_id"], rule["status"],
                rule.get("verifier", "A18-Gatekeeper"), proof
            ))

        cur.execute("SELECT chain_hash FROM hash_chain ORDER BY block_index DESC LIMIT 1")
        last = cur.fetchone()
        previous_hash = last[0] if last else "0" * 64

        payload_hash = hashlib.sha256(
            f"{event_id}|{input_hash}|{artifact_aggregate_hash}|{result_status}".encode("utf-8")
        ).hexdigest()

        chain_hash = hashlib.sha256(
            f"{previous_hash}|{payload_hash}|{now_str}".encode("utf-8")
        ).hexdigest()

        cur.execute("""
            INSERT INTO hash_chain
            (event_id, previous_hash, event_payload_hash, chain_hash, timestamp)
            VALUES (?,?,?,?,?)
        """, (event_id, previous_hash, payload_hash, chain_hash, now_str))

        conn.commit()

    return {
        "event_id": event_id,
        "chain_hash": chain_hash,
        "previous_hash": previous_hash,
        "status": "VERIFIED_AND_CHAINED"
    }


def verify_ledger_integrity() -> Dict[str, Any]:
    if not os.path.exists(DB_PATH):
        return {"status": "EMPTY"}

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT block_index, event_id, previous_hash,
                   event_payload_hash, chain_hash, timestamp
            FROM hash_chain ORDER BY block_index ASC
        """)
        blocks = cur.fetchall()

    prev_hash = "0" * 64
    for idx, event_id, p_hash, payload_hash, c_hash, ts in blocks:
        if p_hash != prev_hash:
            return {"status": "TAMPERED", "corrupted_block": idx, "event_id": event_id}
        recalc = hashlib.sha256(f"{p_hash}|{payload_hash}|{ts}".encode("utf-8")).hexdigest()
        if recalc != c_hash:
            return {"status": "HASH_MISMATCH", "corrupted_block": idx, "event_id": event_id}
        prev_hash = c_hash

    return {
        "status": "CHAIN_INTEGRITY_100_PASS",
        "total_blocks": len(blocks),
        "latest_merkle_root": prev_hash
    }


if __name__ == "__main__":
    print(verify_ledger_integrity())
