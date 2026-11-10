#!/usr/bin/env python3
"""Добавление записи в evidence_log с хэш-цепочкой SHA-256 и подписью узла.
Режимы: --sign-mode {hmac,ed25519,none}
"""
import argparse, base64, hashlib, hmac, json, os, sqlite3, sys
from datetime import datetime, timezone

DEFAULT_DB = os.path.expanduser("~/AntiVavilon/data/knowledge_base.db")
GENESIS = "0" * 64


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sign_hmac(key: bytes, msg: str) -> str:
    return hmac.new(key, msg.encode(), hashlib.sha256).hexdigest()


def sign_ed25519(key_path: str, msg: str) -> str:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    with open(key_path, "rb") as f:
        raw = f.read()
    sk = Ed25519PrivateKey.from_private_bytes(raw)
    return base64.b64encode(sk.sign(msg.encode())).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--act-id", required=True)
    ap.add_argument("--node-id", required=True)
    ap.add_argument("--payload", required=True)
    ap.add_argument("--incident-id", type=int, default=None)
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--sign-mode", choices=("hmac", "ed25519", "none"), default="none")
    ap.add_argument("--sign-key", default=None)
    args = ap.parse_args()

    try:
        payload_obj = json.loads(args.payload)
    except json.JSONDecodeError as e:
        sys.exit(f"payload не JSON: {e}")
    payload_json = canonical_json(payload_obj)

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

        payload_hash = sha256_hex(payload_json)
        entry_hash = sha256_hex(f"{prev_hash}{payload_hash}{args.node_id}{seq}")

        signature = None
        if args.sign_mode == "hmac":
            if not args.sign_key:
                sys.exit("--sign-mode hmac требует --sign-key")
            with open(os.path.expanduser(args.sign_key), "rb") as f:
                key = f.read().strip()
            signature = sign_hmac(key, entry_hash)
        elif args.sign_mode == "ed25519":
            if not args.sign_key:
                sys.exit("--sign-mode ed25519 требует --sign-key")
            signature = "ed25519:" + sign_ed25519(os.path.expanduser(args.sign_key), entry_hash)

        cur.execute(
            """INSERT INTO evidence_log
               (act_id, incident_id, node_id, payload, prev_hash,
                payload_hash, entry_hash, signature, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (args.act_id, args.incident_id, args.node_id, payload_json,
             prev_hash, payload_hash, entry_hash, signature,
             datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        con.commit()

        print(f"OK seq={seq} act_id={args.act_id}")
        print(f"  prev_hash   = {prev_hash}")
        print(f"  payload_hash= {payload_hash}")
        print(f"  entry_hash  = {entry_hash}")
        print(f"  signature   = {signature}")
    except sqlite3.IntegrityError as e:
        con.rollback()
        sys.exit(f"Ошибка целостности: {e}")
    finally:
        con.close()


if __name__ == "__main__":
    main()
