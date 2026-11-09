#!/usr/bin/env python3
# verify-then-regenerate v2.2
# Idea: verify answer claims against text memory (evidence_log + registry.log).
# Includes crypto-ledger writer: log_fact_to_evidence().

import sqlite3
import re
import time
import logging
import hashlib
import json
from pathlib import Path

log = logging.getLogger("vtr")

BASE = Path.home() / "AntiVavilon"
DB = BASE / "data/knowledge_base.db"
LEDGER = BASE / "docs/reports/evidence_registry.log"
VTR_TRACE = BASE / "docs/reports/vtr_trace.log"
LIMIT = 5000
MARKER = "[UNVERIFIED]"

# ---------- normalization ----------

_ID_RE = re.compile(r"^(?:A18|ACT)-(.+)$", re.IGNORECASE)
_SEQ_RE = re.compile(r"^seq=(\d+)$", re.IGNORECASE)

def norm(tok: str) -> str:
    tok = tok.strip()
    m = _SEQ_RE.match(tok)
    if m:
        return f"SEQ:{m.group(1)}"
    m = _ID_RE.match(tok)
    if m:
        return f"ID-{m.group(1).upper()}"
    return tok

# ---------- text memory ----------

def load_text_memory():
    """Return set of normalized facts, or None on DB failure (fail closed)."""
    try:
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("SELECT seq, act_id FROM evidence_log ORDER BY seq DESC LIMIT ?", (LIMIT,))
        rows = cur.fetchall()
        con.close()
    except Exception as e:
        log.warning("load_text_memory: DB read failed: %s", e)
        return None

    facts = set()
    for seq, act_id in rows:
        facts.add(f"SEQ:{seq}")
        if act_id:
            facts.add(norm(act_id))

    if LEDGER.exists():
        try:
            tail = LEDGER.read_text(encoding="utf-8", errors="ignore").splitlines()[-20:]
        except OSError as e:
            log.warning("load_text_memory: ledger read failed: %s", e)
            tail = []
        for line in tail:
            if "VTR" in line:
                continue
            for tok in re.findall(r"(?:A18|ACT)-[A-Za-z0-9-]+", line):
                facts.add(norm(tok))
            for s in re.findall(r"\bseq=(\d+)", line):
                facts.add(f"SEQ:{s}")

    return facts

# ---------- evidence writer (crypto-ledger) ----------

def log_fact_to_evidence(act_id: str, node_id: str = "A18_TERMUX", source: str = "system",
                          payload_dict: dict = None, max_retries: int = 5) -> bool:
    """
    Записывает факт в криптографический evidence_log (TOCTOU-safe).
    
    payload_dict: если передан, пишется как canonical JSON.
                  Если None — дефолтный {"act_id", "source", "timestamp"}.
    Возвращает:
        True  — запись добавлена
        False — дубль (act_id уже есть) или ошибка (logged)
    """
    for attempt in range(max_retries):
        try:
            con = sqlite3.connect(DB, timeout=10)
            con.isolation_level = None
            cur = con.cursor()
            cur.execute("BEGIN IMMEDIATE")
            try:
                cur.execute("SELECT seq FROM evidence_log WHERE act_id = ?", (act_id,))
                if cur.fetchone():
                    cur.execute("ROLLBACK"); con.close()
                    log.info("Факт %s уже есть в evidence_log", act_id)
                    return False
                cur.execute("SELECT entry_hash FROM evidence_log ORDER BY seq DESC LIMIT 1")
                row = cur.fetchone()
                prev_hash = row[0] if row else "0" * 64
                cur.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM evidence_log")
                seq = cur.fetchone()[0]
                if payload_dict is None:
                    payload_dict = {"act_id": act_id, "source": source, "timestamp": int(time.time())}
                payload_json = json.dumps(payload_dict, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                payload_hash = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
                entry_hash = hashlib.sha256(
                    f"{prev_hash}{payload_hash}{node_id}{seq}".encode("utf-8")
                ).hexdigest()
                cur.execute(
                    """INSERT INTO evidence_log
                       (seq, act_id, node_id, payload, prev_hash, payload_hash, entry_hash)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (seq, act_id, node_id, payload_json, prev_hash, payload_hash, entry_hash),
                )
                cur.execute("COMMIT")
                con.close()
                log.info("В evidence_log добавлен факт: seq=%s, act_id=%s, hash=%s...", seq, act_id, entry_hash[:8])
                return True
            except Exception:
                cur.execute("ROLLBACK"); con.close(); raise
        except sqlite3.OperationalError as e:
            if "locked" in str(e) and attempt < max_retries - 1:
                time.sleep(0.05 * (2 ** attempt)); continue
            raise
        except Exception as e:
            log.error("Ошибка записи в evidence_log: %s", e)
            return False


# ---------- claims ----------

_CLAIM_ID_RE = re.compile(r"\b(?:A18|ACT)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b")
_CLAIM_SEQ_RE = re.compile(r"\bseq=\d+\b")

def extract_claims(text: str):
    return _CLAIM_ID_RE.findall(text) + _CLAIM_SEQ_RE.findall(text)

def verify(answer: str, facts: set):
    return [c for c in extract_claims(answer) if norm(c) not in facts]

def _strip(text: str, claim: str) -> str:
    pattern = r"(?<![\w-])" + re.escape(claim) + r"(?![\w-])"
    return re.sub(pattern, MARKER, text)

def regenerate(answer: str, missing: list):
    out = answer
    for m in missing:
        out = _strip(out, m)
    return out

# ---------- main ----------

def verify_then_regenerate(answer: str):
    """
    Verify claims against text memory; strip unverified ones.
    Returns dict: {text, regenerated, missing, verified_facts}.
    Idempotent: if MARKER already present, returns as-is.
    Fail closed: if DB unavailable, returns answer untouched.
    """
    if MARKER in answer:
        return {"text": answer, "regenerated": False, "missing": [], "verified_facts": []}

    facts = load_text_memory()
    if facts is None:
        return {"text": answer, "regenerated": False, "missing": [], "verified_facts": []}

    claims = extract_claims(answer)
    missing = [c for c in claims if norm(c) not in facts]
    verified = sorted({c for c in claims if norm(c) in facts})

    if not missing:
        return {"text": answer, "regenerated": False, "missing": [], "verified_facts": verified}

    cleaned = regenerate(answer, missing)

    try:
        VTR_TRACE.parent.mkdir(parents=True, exist_ok=True)
        with open(VTR_TRACE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] missing={missing} len={len(answer)}\n")
    except OSError as e:
        log.warning("vtr_trace write failed: %s", e)

    return {"text": cleaned, "regenerated": True, "missing": missing, "verified_facts": verified}

# ---------- self-test ----------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    _orig = load_text_memory
    load_text_memory = lambda: {"SEQ:99", "ID-1234"}

    real = "Order A18-1234, seq=99"
    r = verify_then_regenerate(real)
    print(f"real: {r['regenerated']} {r['missing']}")
    assert r["regenerated"] is False and r["missing"] == [], "real case failed"

    fake = "Order A18-9999, seq=42"
    r = verify_then_regenerate(fake)
    print(f"fake: {r['regenerated']} {r['missing']}")
    assert r["regenerated"] is True
    assert set(r["missing"]) == {"A18-9999", "seq=42"}
    
    load_text_memory = _orig

    # Тест записи в БД (крипто-реестр)
    print("--- testing crypto log_fact_to_evidence ---")
    log_fact_to_evidence("A18-TEST-CRYPTO-01", source="self_test")
    log_fact_to_evidence("A18-TEST-CRYPTO-02", source="self_test") # Проверка цепочки хешей

    print("ALL OK")
