#!/usr/bin/env python3
"""Independent Release Gate for A18.Interface.

This verifier intentionally does not import a18_interface.py. It checks the
package as an external artifact: files, hashes, Python compilation/tests,
security invariants, and (optionally) evidence/state invariants in a DB.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sqlite3, subprocess, sys, tempfile, zipfile
from pathlib import Path

REQUIRED = {
    "a18_interface.py", "static/index.html", "tests/test_interface.py",
    "install_termux.sh", "run.sh", "README.md", "VERSION", "SHA256SUMS",
}
FORBIDDEN = {"delete_everything", "send_message", "publish", "payment", "tap", "swipe"}


def fail(msg: str) -> None:
    raise RuntimeError(msg)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_files(root: Path) -> None:
    names = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    if any("__pycache__/" in n or n.endswith(".pyc") for n in names):
        fail("release contains __pycache__ or .pyc")
    missing = REQUIRED - names
    if missing:
        fail(f"missing required files: {sorted(missing)}")


def check_hash_manifest(root: Path) -> None:
    for line in (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(maxsplit=1)
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]):
            fail(f"invalid SHA256SUMS line: {line}")
        digest, rel = parts
        path = root / rel
        if not path.is_file():
            fail(f"manifest points to missing file: {rel}")
        if sha256(path) != digest:
            fail(f"hash mismatch: {rel}")


def check_source(root: Path) -> None:
    src = (root / "a18_interface.py").read_text(encoding="utf-8")
    if 'APP_VERSION = "0.2.0"' not in src:
        fail("unexpected application version")
    for needle in ('DEFAULT_HOST = "127.0.0.1"', 'SameSite=Strict', 'HttpOnly',
                   'UPDATE interface_actions SET status=\'approved\' WHERE id=? AND status=\'pending\'',
                   'interface_evidence', 'stdout_sha256', 'stderr_sha256'):
        if needle not in src:
            fail(f"missing security/evidence invariant: {needle}")
    if 'self._run([str(core)' not in src:
        fail("executor allowlist invariant missing")
    if any(re.search(r"[\"']" + re.escape(x) + r"[\"']", src, re.I) for x in FORBIDDEN):
        fail("forbidden action name found in source")
    ui = (root / "static/index.html").read_text(encoding="utf-8")
    if "const TOKEN=" in ui or "__A18_TOKEN__" in ui:
        fail("token appears to be embedded in UI")


def run_python_checks(root: Path) -> None:
    py_files = [root / "a18_interface.py", root / "release_gate.py", root / "tests/test_interface.py"]
    subprocess.run([sys.executable, "-m", "py_compile", *map(str, py_files)], cwd=root, check=True)
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=root, check=True)


def check_db(db: Path) -> dict[str, int]:
    if not db.exists():
        fail(f"DB not found: {db}")
    conn = sqlite3.connect(db)
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required = {"interface_actions", "interface_evidence", "interface_policy_decisions", "interface_events", "interface_settings"}
        if not required.issubset(tables):
            fail(f"DB missing required tables: {sorted(required - tables)}")
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            fail(f"SQLite integrity_check: {integrity}")
        rows = conn.execute("SELECT id,status,evidence_id,verification FROM interface_actions ORDER BY id").fetchall()
        counts = {s: 0 for s in ("pending", "approved", "done", "failed", "cancelled")}
        for action_id, status, evidence_id, verification in rows:
            if status not in counts:
                fail(f"unknown action status id={action_id}: {status}")
            counts[status] += 1
            if status in ("done", "failed"):
                if evidence_id is None or verification not in ("VERIFIED", "REJECTED"):
                    fail(f"terminal action lacks valid evidence/verification id={action_id}")
                ev = conn.execute("SELECT verdict FROM interface_evidence WHERE id=? AND action_id=?", (evidence_id, action_id)).fetchone()
                if not ev or ev[0] != verification:
                    fail(f"evidence mismatch id={action_id}")
            if status == "approved":
                # Approved is an execution-in-flight state; it must not already carry terminal evidence.
                if evidence_id is not None or verification is not None:
                    fail(f"approved action already has terminal evidence id={action_id}")
        dangling = conn.execute("""
            SELECT e.id FROM interface_evidence e
            LEFT JOIN interface_actions a ON a.id=e.action_id
            WHERE a.id IS NULL
        """).fetchone()
        if dangling:
            fail(f"dangling evidence id={dangling[0]}")
        return counts
    finally:
        conn.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    ap.add_argument("--db", type=Path)
    ap.add_argument("--zip", dest="zip_path", type=Path)
    args = ap.parse_args()
    root = args.root.resolve()
    check_files(root); check_hash_manifest(root); check_source(root); run_python_checks(root)
    counts = check_db(args.db.resolve()) if args.db else None
    if args.zip_path:
        with zipfile.ZipFile(args.zip_path) as z:
            bad = [n for n in z.namelist() if "__pycache__/" in n or n.endswith(".pyc")]
            if bad: fail("ZIP contains cache artifacts: " + ", ".join(bad))
            bad_required = [n for n in REQUIRED if f"a18-interface/{n}" not in z.namelist()]
            if bad_required: fail(f"ZIP missing required files: {bad_required}")
            if z.testzip() is not None: fail("ZIP CRC test failed")
    print("A18 INTERFACE INDEPENDENT RELEASE GATE: PASS")
    print("package: PASS | hashes: PASS | source invariants: PASS | python/tests: PASS")
    if counts is not None:
        print("db: PASS | actions=" + json.dumps(counts, sort_keys=True))
    if args.zip_path: print("zip: PASS")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"A18 INTERFACE INDEPENDENT RELEASE GATE: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
