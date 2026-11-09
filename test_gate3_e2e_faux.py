import shutil, sqlite3, tempfile, hashlib, importlib.util, sys, subprocess
from pathlib import Path

PROD_COMM = Path.home() / "AntiVavilon" / "antivavilon.db"
PROD_EVID = Path.home() / "AntiVavilon" / "data" / "knowledge_base.db"
FAUX_SEAL = "FAUXSEALGATE3"
FAUX_ORDER = 1
FAUX_CLIENT = "Faux Client"
FAUX_PRICE = 1000

if __name__ == '__main__':
    sys.path.insert(0, str(Path.home() / "AntiVavilon"))
    sys.path.insert(0, str(Path.home() / "AntiVavilon" / "scripts"))

    prod_comm_hash_before = hashlib.sha256(PROD_COMM.read_bytes()).hexdigest()
    prod_evid_hash_before = hashlib.sha256(PROD_EVID.read_bytes()).hexdigest()
    print(f"[SAFETY] prod comm sha256 = {prod_comm_hash_before[:16]}...")
    print(f"[SAFETY] prod evid sha256 = {prod_evid_hash_before[:16]}...")

    tmp = Path(tempfile.gettempdir()) / "gate3_faux"
    tmp.mkdir(exist_ok=True)
    tmp_comm = tmp / "antivavilon.db"
    tmp_evid = tmp / "knowledge_base.db"
    tmp_certs = tmp / "certs"
    tmp_certs.mkdir(exist_ok=True)
    shutil.copy(PROD_COMM, tmp_comm)
    shutil.copy(PROD_EVID, tmp_evid)
    print(f"[SETUP] tmp_comm = {tmp_comm}")
    print(f"[SETUP] tmp_evid = {tmp_evid}")

    con = sqlite3.connect(tmp_comm)
    pre_status = con.execute("SELECT status FROM commercial_artifacts WHERE id=?", (FAUX_ORDER,)).fetchone()
    con.close()
    print(f"[PRE] artifact status = {pre_status}")

    con = sqlite3.connect(tmp_evid)
    pre_count = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    con.close()
    print(f"[PRE] evidence_log count = {pre_count}")

    spec = importlib.util.spec_from_file_location("kaspi_gate", "scripts/kaspi_gate.py")
    kg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kg)

    kg.DB_PATH = tmp_comm
    kg.CERT_DIR = tmp_certs
    kg.make_qr_base64 = lambda *a, **kw: "FAKEQRBASE64"
    kg.detect_lan_ip = lambda: "127.0.0.1"

    import verify_then_regenerate as vtr
    original_vtr_db = vtr.DB
    vtr.DB = tmp_evid

    try:
        print(f"\n[CALL] seal_and_certify({FAUX_ORDER}, {FAUX_CLIENT!r}, {FAUX_SEAL!r}, {FAUX_PRICE})")
        kg.seal_and_certify(FAUX_ORDER, FAUX_CLIENT, FAUX_SEAL, FAUX_PRICE)
    finally:
        vtr.DB = original_vtr_db

    con = sqlite3.connect(tmp_comm)
    post_status = con.execute("SELECT status FROM commercial_artifacts WHERE id=?", (FAUX_ORDER,)).fetchone()
    con.close()
    print(f"\n[POST] artifact status = {post_status}")

    con = sqlite3.connect(tmp_evid); con.row_factory = sqlite3.Row
    post_count = con.execute("SELECT COUNT(*) FROM evidence_log").fetchone()[0]
    ev_row = con.execute("SELECT seq, act_id, payload, entry_hash FROM evidence_log WHERE act_id=?", (f"PAY-ART-{FAUX_SEAL}",)).fetchone()
    con.close()
    print(f"[POST] evidence_log count = {post_count}")
    if ev_row:
        print(f"[POST] evidence seq={ev_row['seq']} act_id={ev_row['act_id']} hash={ev_row['entry_hash'][:16]}...")
        print(f"[POST] payload: {ev_row['payload'][:200]}...")
    else:
        print("[POST] evidence record NOT FOUND")

    svg_path = tmp_certs / f"sovereign_cert_{FAUX_ORDER}.svg"
    print(f"[POST] SVG exists = {svg_path.exists()}, size = {svg_path.stat().st_size if svg_path.exists() else 0} bytes")

    r = subprocess.run(["python3", "scripts/verify_evidence_chain.py", str(tmp_evid)], capture_output=True, text=True)
    print(f"[CHAIN] exit = {r.returncode}")
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)

    ok = True
    if not post_status or post_status[0] != 'PAID':
        print("❌ artifact not PAID in test copy"); ok = False
    if post_count != pre_count + 1:
        print(f"❌ evidence count: expected {pre_count + 1}, got {post_count}"); ok = False
    if not ev_row:
        print("❌ evidence row missing"); ok = False
    if not svg_path.exists() or svg_path.stat().st_size == 0:
        print("❌ SVG missing or empty"); ok = False
    if r.returncode != 0:
        print("❌ chain broken"); ok = False

    prod_comm_hash_after = hashlib.sha256(PROD_COMM.read_bytes()).hexdigest()
    prod_evid_hash_after = hashlib.sha256(PROD_EVID.read_bytes()).hexdigest()
    if prod_comm_hash_before != prod_comm_hash_after:
        print(f"❌ PROD comm CHANGED"); ok = False
    if prod_evid_hash_before != prod_evid_hash_after:
        print(f"❌ PROD evid CHANGED"); ok = False
    print(f"\n[SAFETY] prod unchanged: {prod_comm_hash_before == prod_comm_hash_after and prod_evid_hash_before == prod_evid_hash_after}")

    print(f"\n{'PASS' if ok else 'FAIL'}: Gate 3 e2e faux")
    sys.exit(0 if ok else 1)
