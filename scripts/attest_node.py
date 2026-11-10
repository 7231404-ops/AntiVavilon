#!/usr/bin/env python3
"""Самоаттестация узла: фиксирует публичный ключ и отпечаток в evidence_log."""
import argparse, base64, hashlib, json, os, sqlite3, sys
from datetime import datetime, timezone
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

DEFAULT_DB  = os.path.expanduser("~/AntiVavilon/data/knowledge_base.db")
DEFAULT_KEY = os.path.expanduser("~/AntiVavilon/keys/tch20.ed25519.key")
DEFAULT_PUB = os.path.expanduser("~/AntiVavilon/keys/tch20.ed25519.pub")
GENESIS = "0" * 64


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-id", required=True)
    ap.add_argument("--db",  default=DEFAULT_DB)
    ap.add_argument("--key", default=DEFAULT_KEY)
    ap.add_argument("--pub", default=DEFAULT_PUB)
    args = ap.parse_args()

    with open(os.path.expanduser(args.pub), "rb") as f:
        pub_raw = f.read()
    with open(os.path.expanduser(args.key), "rb") as f:
        sk_raw = f.read()

    pub_hex = pub_raw.hex()
    pub_b64 = base64.b64encode(pub_raw).decode()
    key_fingerprint = sha256_hex(pub_hex)

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    try:
        cur = con.cursor()
        row = cur.execute(
            "SELECT entry_hash FROM evidence_log ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        prev_hash = row["entry_hash"] if row else GENESIS

        seq_row = cur.execute(
            "SELECT COALESCE((SELECT seq FROM sqlite_sequence WHERE name='evidence_log'), 0) + 1"
        ).fetchone()
        seq = seq_row[0]

        payload = {
            "type": "node_attestation",
            "node_id": args.node_id,
            "key_algorithm": "ed25519",
            "pubkey_hex": pub_hex,
            "pubkey_b64": pub_b64,
            "key_fingerprint_sha256": key_fingerprint,
            "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "protocol_version": "A18-evidence-v1",
        }
        payload_json = canonical_json(payload)
        payload_hash = sha256_hex(payload_json)
        entry_hash = sha256_hex(f"{prev_hash}{payload_hash}{args.node_id}{seq}")

        sk = Ed25519PrivateKey.from_private_bytes(sk_raw)
        signature = "ed25519:" + base64.b64encode(sk.sign(entry_hash.encode())).decode()

        act_id = f"ACT-ATTEST-{args.node_id}"
        cur.execute(
            """INSERT INTO evidence_log
               (act_id, incident_id, node_id, payload, prev_hash,
                payload_hash, entry_hash, signature, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (act_id, None, args.node_id, payload_json, prev_hash,
             payload_hash, entry_hash, signature,
             datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        con.commit()

        print(f"OK seq={seq} act_id={act_id}")
        print(f"  node_id         = {args.node_id}")
        print(f"  pubkey_hex      = {pub_hex}")
        print(f"  key_fingerprint = {key_fingerprint}")
        print(f"  prev_hash       = {prev_hash}")
        print(f"  entry_hash      = {entry_hash}")
        print(f"  signature       = {signature}")
    except sqlite3.IntegrityError as e:
        con.rollback()
        sys.exit(f"Ошибка целостности: {e}")
    finally:
        con.close()


if __name__ == "__main__":
    main()
