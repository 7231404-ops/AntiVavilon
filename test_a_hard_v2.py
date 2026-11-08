import shutil, sqlite3, multiprocessing, random, tempfile, hashlib, sys, time
from pathlib import Path

PROD_DB = Path.home() / "AntiVavilon" / "data" / "knowledge_base.db"
EXPECTED_PROD_COUNT = 7

def worker(args):
    worker_id, db_path, fix_module = args
    # Импорт ПОСЛЕ spawn — модуль свежий
    if fix_module == "gate2fix":
        import verify_then_regenerate_gate2fix as mod
    else:
        import verify_then_regenerate as mod
    mod.DB = Path(db_path)  # override в дочернем процессе (правильно)
    results = []
    for i in range(20):
        act_id = f"A18-V2-{worker_id}-{i}-{random.randint(100000,999999)}"
        try:
            mod.log_fact_to_evidence(act_id, source="v2_test")
            results.append("OK")
        except Exception as e:
            results.append(f"ERR:{type(e).__name__}:{str(e)[:40]}")
    return results

if __name__ == '__main__':
    try: multiprocessing.set_start_method('spawn')
    except RuntimeError: pass

    # SAFETY: assert prod count before any write
    con = sqlite3.connect(f"file:{PROD_DB}?mode=ro", uri=True)
    n = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    con.close()
    if n != EXPECTED_PROD_COUNT:
        sys.exit(f"ABORT: prod has {n} records, expected {EXPECTED_PROD_COUNT}")
    print(f"[SAFETY] prod has {n} records, OK to proceed")

    tmp = Path(tempfile.gettempdir())
    test_db = tmp / "gate2_v2.db"
    shutil.copy(PROD_DB, test_db)
    print(f"[SETUP] test DB: {test_db} ({test_db.stat().st_size} bytes)")

    print("=== TEST A-HARD v2: 10 processes x 20, 0 delay ===")
    args_list = [(i, str(test_db), "gate2fix") for i in range(10)]
    with multiprocessing.Pool(processes=10) as pool:
        all_results = pool.map(worker, args_list)
    flat = [r for s in all_results for r in s]
    errors = [r for r in flat if r != "OK"]
    print(f"Total: {len(flat)}, Errors: {len(errors)}")
    if errors: print("Sample:", errors[:5])

    # Verify chain on TEST db (not prod)
    con = sqlite3.connect(test_db); con.row_factory = sqlite3.Row
    rows = con.execute("SELECT seq, payload, prev_hash, payload_hash, node_id, entry_hash FROM evidence_log ORDER BY seq").fetchall()
    con.close()
    print(f"[CHAIN] total records in test DB: {len(rows)} (expected {EXPECTED_PROD_COUNT + 200})")
    prev = "0"*64; ok = True
    for r in rows:
        ph = hashlib.sha256(r["payload"].encode()).hexdigest()
        eh = hashlib.sha256(f'{r["prev_hash"]}{r["payload_hash"]}{r["node_id"]}{r["seq"]}'.encode()).hexdigest()
        if r["prev_hash"] != prev or ph != r["payload_hash"] or eh != r["entry_hash"]:
            ok = False; print(f"CHAIN BREAK seq={r['seq']}"); break
        prev = r["entry_hash"]
    print(f"Result: {'PASS' if not errors and ok else 'FAIL'}")

    # SAFETY: prod must remain unchanged
    con = sqlite3.connect(f"file:{PROD_DB}?mode=ro", uri=True)
    n2 = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    con.close()
    print(f"[SAFETY] prod after test: {n2} records (expected {EXPECTED_PROD_COUNT})")
    if n2 != EXPECTED_PROD_COUNT:
        print("CRITICAL: PROD WAS MODIFIED")

    if test_db.exists(): test_db.unlink()
