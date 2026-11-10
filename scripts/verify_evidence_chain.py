#!/usr/bin/env python3
"""Проверка целостности evidence_log и подписей узлов.
Поддерживает HMAC-SHA256 и Ed25519 (cryptography).
"""
import base64, hashlib, hmac, os, sqlite3, sys

DEFAULT_DB  = os.path.expanduser("~/AntiVavilon/data/knowledge_base.db")
DEFAULT_HMAC_KEY = os.path.expanduser("~/AntiVavilon/keys/tch20.key")
DEFAULT_ED_PUB   = os.path.expanduser("~/AntiVavilon/keys/tch20.ed25519.pub")
GENESIS = "0" * 64


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_bytes(path):
    if not path or not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return f.read().strip()


def verify_hmac(key: bytes, entry_hash: str, sig: str) -> bool:
    exp = hmac.new(key, entry_hash.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(exp, sig)


def verify_ed25519(pub_bytes: bytes, entry_hash: str, sig_b64: str) -> bool:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    try:
        Ed25519PublicKey.from_public_bytes(pub_bytes).verify(
            base64.b64decode(sig_b64), entry_hash.encode()
        )
        return True
    except InvalidSignature:
        return False


def main():
    db  = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DB
    hmac_key = load_bytes(DEFAULT_HMAC_KEY)
    ed_pub   = load_bytes(DEFAULT_ED_PUB)

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT seq, act_id, node_id, payload, prev_hash, payload_hash, "
        "entry_hash, signature FROM evidence_log ORDER BY seq"
    ).fetchall()

    if not rows:
        print("evidence_log пуст — нечего проверять")
        return 0

    expected_prev = GENESIS
    ok = True
    for r in rows:
        problems = []
        if r["prev_hash"] != expected_prev:
            problems.append("prev_hash != entry_hash(seq-1)")
        if sha256_hex(r["payload"]) != r["payload_hash"]:
            problems.append("payload_hash не соответствует payload")
        calc_entry = sha256_hex(
            f"{r['prev_hash']}{r['payload_hash']}{r['node_id']}{r['seq']}"
        )
        if calc_entry != r["entry_hash"]:
            problems.append("entry_hash не соответствует формуле")

        sig = r["signature"]
        if sig is None:
            sig_status = "unsigned"
        elif sig.startswith("ed25519:"):
            if ed_pub is None:
                sig_status = "sig-skip(no pubkey)"
            elif verify_ed25519(ed_pub, r["entry_hash"], sig[len("ed25519:"):]):
                sig_status = "signed(ed25519) OK"
            else:
                sig_status = "BADSIG(ed25519)"
                problems.append("Ed25519 подпись не совпадает")
        else:
            if hmac_key is None:
                sig_status = "sig-skip(no hmac key)"
            elif verify_hmac(hmac_key, r["entry_hash"], sig):
                sig_status = "signed(hmac) OK"
            else:
                sig_status = "BADSIG(hmac)"
                problems.append("HMAC подпись не совпадает")

        if problems:
            ok = False
            print(f"BROKEN seq={r['seq']} act_id={r['act_id']} [{sig_status}]: "
                  + "; ".join(problems))
        else:
            print(f"OK     seq={r['seq']} act_id={r['act_id']} [{sig_status}]")

        expected_prev = r["entry_hash"]

    con.close()
    print(f"\nВсего записей: {len(rows)}. Результат: {'OK' if ok else 'BROKEN'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
