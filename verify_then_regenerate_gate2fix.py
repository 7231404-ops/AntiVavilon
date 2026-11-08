"""Gate 2 fix: TOCTOU-safe log_fact_to_evidence. Не применять в прод без PASS A-hard."""
import sqlite3, hashlib, json, time, logging
from pathlib import Path

log = logging.getLogger("vtr.gate2fix")
DB = Path.home() / "AntiVavilon" / "data" / "knowledge_base.db"

def log_fact_to_evidence(act_id, node_id="A18_TERMUX", source="system", max_retries=5):
    for attempt in range(max_retries):
        try:
            con = sqlite3.connect(DB, timeout=10)
            con.isolation_level = None
            cur = con.cursor()
            cur.execute("BEGIN IMMEDIATE")
            try:
                cur.execute("SELECT seq FROM evidence_log WHERE act_id = ?", (act_id,))
                if cur.fetchone():
                    cur.execute("ROLLBACK"); con.close(); return
                cur.execute("SELECT entry_hash FROM evidence_log ORDER BY seq DESC LIMIT 1")
                row = cur.fetchone()
                prev_hash = row[0] if row else "0"*64
                cur.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM evidence_log")
                seq = cur.fetchone()[0]
                payload_json = json.dumps({"act_id": act_id, "source": source, "timestamp": int(time.time())},
                                          sort_keys=True, separators=(",", ":"))
                payload_hash = hashlib.sha256(payload_json.encode()).hexdigest()
                entry_hash = hashlib.sha256(f"{prev_hash}{payload_hash}{node_id}{seq}".encode()).hexdigest()
                cur.execute("INSERT INTO evidence_log (seq, act_id, node_id, payload, prev_hash, payload_hash, entry_hash) VALUES (?,?,?,?,?,?,?)",
                            (seq, act_id, node_id, payload_json, prev_hash, payload_hash, entry_hash))
                cur.execute("COMMIT")
                con.close()
                return
            except Exception:
                cur.execute("ROLLBACK"); con.close(); raise
        except sqlite3.OperationalError as e:
            if "locked" in str(e) and attempt < max_retries - 1:
                time.sleep(0.05 * (2 ** attempt)); continue
            raise
