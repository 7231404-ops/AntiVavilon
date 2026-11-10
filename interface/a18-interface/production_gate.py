#!/usr/bin/env python3
"""A18.Interface production gate: read-only verification of a live SQLite DB."""
from __future__ import annotations
import argparse, hashlib, json, re, sqlite3, sys, tempfile
from pathlib import Path

REQUIRED = {"interface_actions","interface_policy_decisions","interface_evidence","interface_events","interface_settings"}
TERMINAL = {"done":"VERIFIED", "failed":"REJECTED"}
ALLOWED = {"pending": {"approved","cancelled"}, "approved": {"done","failed"}}


def fail(msg: str) -> None: raise RuntimeError(msg)

def sha256_file(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()

def ro_connect(path: Path):
    if not path.is_file(): fail(f"DB not found: {path}")
    return sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True, timeout=5)

def snapshot(path: Path) -> Path:
    # SQLite online backup reads a live DB without writing to it.
    fd, name = tempfile.mkstemp(prefix="a18_prod_gate_", suffix=".db")
    Path(name).unlink(missing_ok=True)
    dst=sqlite3.connect(name)
    src=ro_connect(path)
    try: src.backup(dst)
    finally: src.close(); dst.close()
    return Path(name)

def parse_details(s: str) -> dict:
    try: x=json.loads(s)
    except Exception: return {}
    return x if isinstance(x,dict) else {}

def check_db(db: Path) -> dict:
    conn=sqlite3.connect(db); conn.row_factory=sqlite3.Row
    try:
        tables={r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        missing=REQUIRED-tables
        if missing: fail("missing required tables: "+", ".join(sorted(missing)))
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != 'ok': fail("SQLite integrity_check failed")
        fk=conn.execute("PRAGMA foreign_key_check").fetchall()
        if fk: fail(f"foreign_key_check failed: {len(fk)} violation(s)")
        counts={s:0 for s in ("pending","approved","done","failed","cancelled")}
        actions=conn.execute("SELECT id,status,evidence_id,verification,request_id,kind,risk FROM interface_actions ORDER BY id").fetchall()
        req_seen=set()
        for a in actions:
            aid=a['id']; st=a['status']; req=a['request_id']
            if st not in counts: fail(f"unknown status id={aid}: {st}")
            counts[st]+=1
            if req:
                if req in req_seen: fail(f"duplicate request_id: {req}")
                req_seen.add(req)
            if st in TERMINAL:
                if a['evidence_id'] is None or a['verification'] != TERMINAL[st]: fail(f"terminal evidence invariant failed id={aid}")
                ev=conn.execute("SELECT verdict,action_id,sha256,details FROM interface_evidence WHERE id=?",(a['evidence_id'],)).fetchone()
                if not ev or ev['action_id']!=aid or ev['verdict']!=a['verification']: fail(f"evidence linkage failed id={aid}")
                d=parse_details(ev['details'])
                if req and d.get('request_id') not in (None,req): fail(f"request_id mismatch in evidence id={ev['action_id']}")
                if st=='done' and (a['exit_code'] is None or a['stdout_sha256'] is None or a['stderr_sha256'] is None): fail(f"successful action missing execution hashes id={aid}")
            if st=='approved' and (a['evidence_id'] is not None or a['verification'] is not None): fail(f"approved action already terminal id={aid}")
        dangling=conn.execute("SELECT e.id FROM interface_evidence e LEFT JOIN interface_actions a ON a.id=e.action_id WHERE a.id IS NULL LIMIT 1").fetchone()
        if dangling: fail(f"dangling evidence id={dangling[0]}")
        # Policy must exist for every action request_id.
        for a in actions:
            if not a['request_id']: fail(f"action missing request_id id={a['id']}")
            p=conn.execute("SELECT verdict,action_kind,risk FROM interface_policy_decisions WHERE request_id=? ORDER BY id DESC LIMIT 1",(a['request_id'],)).fetchone()
            if not p or p['verdict']!='ALLOW' or p['action_kind']!=a['kind'] or p['risk']!=a['risk']:
                fail(f"policy linkage failed id={a['id']}")
        return counts
    finally: conn.close()

def main():
    ap=argparse.ArgumentParser(description='A18.Interface Production Gate (read-only)')
    ap.add_argument('--db',required=True,type=Path)
    ap.add_argument('--no-snapshot',action='store_true',help='verify direct read-only DB instead of an online backup snapshot')
    args=ap.parse_args(); db=args.db.resolve()
    before=sha256_file(db)
    work=db if args.no_snapshot else snapshot(db)
    try:
        counts=check_db(work)
        after=sha256_file(db)
        print('A18 INTERFACE PRODUCTION GATE: PASS')
        print('source_db: READ-ONLY')
        print('integrity: PASS | foreign_keys: PASS | policy/evidence linkage: PASS')
        print('actions='+json.dumps(counts,sort_keys=True))
        print('db_sha256_before='+before)
        print('db_sha256_after='+after)
        print('source_db_unchanged='+str(before==after).upper())
        if before!=after: fail('DB changed during gate; repeat during quiescent window')
    finally:
        if not args.no_snapshot and work!=db: work.unlink(missing_ok=True)

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('A18 INTERFACE PRODUCTION GATE: FAIL: '+str(e),file=sys.stderr); raise SystemExit(1)
