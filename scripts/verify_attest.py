#!/usr/bin/env python3
"""ACT-ATTEST-<node>: pubkey_hex в акте == содержимому .pub файла."""
import json, os, sqlite3, sys

DEFAULT_DB  = os.path.expanduser("~/AntiVavilon/data/knowledge_base.db")
DEFAULT_PUB = os.path.expanduser("~/AntiVavilon/keys/tch20.ed25519.pub")


def main():
    db  = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DB
    pub = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_PUB
    node = sys.argv[3] if len(sys.argv) > 3 else "TCH-20"

    act_id = f"ACT-ATTEST-{node}"
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    row = con.execute(
        "SELECT payload FROM evidence_log WHERE act_id = ?", (act_id,)
    ).fetchone()
    con.close()

    if not row:
        print(f"NOT FOUND: {act_id}")
        return 1

    payload = json.loads(row[0])
    pub_in_db = payload.get("pubkey_hex", "")
    fp_in_db  = payload.get("key_fingerprint_sha256", "")

    with open(os.path.expanduser(pub), "rb") as f:
        pub_on_disk = f.read().hex()

    ok = (pub_in_db == pub_on_disk)
    print(f"act_id          : {act_id}")
    print(f"pubkey (in DB)  : {pub_in_db}")
    print(f"pubkey (on disk): {pub_on_disk}")
    print(f"fingerprint     : {fp_in_db}")
    print(f"match           : {'OK' if ok else 'MISMATCH'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
