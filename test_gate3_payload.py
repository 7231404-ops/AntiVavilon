import shutil, sqlite3, tempfile, hashlib
from pathlib import Path
import verify_then_regenerate as vtr

PROD_DB = Path.home() / "AntiVavilon" / "data" / "knowledge_base.db"
PROD_COUNT_BEFORE = 7

if __name__ == '__main__':
    con = sqlite3.connect(f"file:{PROD_DB}?mode=ro", uri=True)
    n = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    con.close()
    assert n == PROD_COUNT_BEFORE, f"ABORT: prod={n}, expected {PROD_COUNT_BEFORE}"

    tmp = Path(tempfile.gettempdir()) / "gate3_payload.db"
    shutil.copy(PROD_DB, tmp)
    vtr.DB = tmp

    payload = {"event": "PAYMENT_CONFIRMED", "artifact_id": 99999, "amount": 100,
               "currency": "KZT", "seal": "GATETEST-001", "source": "gate3_test",
               "timestamp": 1730000000}

    print("[1] write new fact")
    ok1 = vtr.log_fact_to_evidence("PAY-ART-GATETEST-001", node_id="A18_GATE3_TEST",
                                    payload_dict=payload)
    assert ok1 is True, f"expected True, got {ok1}"
    print(f"    ok={ok1}")

    print("[2] idempotency — same act_id")
    ok2 = vtr.log_fact_to_evidence("PAY-ART-GATETEST-001", node_id="A18_GATE3_TEST",
                                    payload_dict=payload)
    assert ok2 is False, f"expected False (duplicate), got {ok2}"
    print(f"    ok={ok2}")

    print("[3] verify canonical payload in db")
    con = sqlite3.connect(tmp); con.row_factory = sqlite3.Row
    r = con.execute("SELECT seq, payload, prev_hash, payload_hash, entry_hash FROM evidence_log WHERE act_id='PAY-ART-GATETEST-001'").fetchone()
    print(f"    seq={r['seq']} payload_len={len(r['payload'])}")
    assert r['seq'] == 11, f"expected seq=11, got {r['seq']}"
    # canonical format: no spaces after commas/colons
    assert ', ' not in r['payload'] and ': ' not in r['payload'], "payload not canonical"
    # hash chain
    expected_ph = hashlib.sha256(r['payload'].encode()).hexdigest()
    assert r['payload_hash'] == expected_ph, "payload_hash mismatch"
    print(f"    canonical OK, chain OK")
    con.close()

    print("[4] verify_evidence_chain on test db")
    import subprocess
    res = subprocess.run(["python3", "scripts/verify_evidence_chain.py", str(tmp)], capture_output=True, text=True)
    print(f"    exit={res.returncode}")
    assert res.returncode == 0, f"chain broken:\n{res.stdout}\n{res.stderr}"

    print("[5] prod unchanged check")
    con = sqlite3.connect(f"file:{PROD_DB}?mode=ro", uri=True)
    n2 = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    con.close()
    assert n2 == PROD_COUNT_BEFORE, f"PROD CHANGED: {n2}"
    print(f"    prod still {n2}")

    tmp.unlink()
    print("\nPASS: Gate 3 payload + idempotency + canonical + chain")
