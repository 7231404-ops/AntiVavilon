import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).parent.parent.parent / "a18_audit_log.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            domain TEXT,
            verdict TEXT NOT NULL,
            decision TEXT NOT NULL,
            matched_rule TEXT,
            query TEXT,
            reason TEXT,
            evidence_hash TEXT NOT NULL,
            ruleset_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def log_evaluation(result):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Извлечение данных из EvaluationResult
    res_dict = result if isinstance(result, dict) else result.__dict__
    
    cursor.execute("""
        INSERT INTO audit_logs (
            timestamp, domain, verdict, decision, matched_rule, query, reason, evidence_hash, ruleset_hash
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        res_dict.get("timestamp", datetime.now(timezone.utc).isoformat()),
        res_dict.get("matched_rule_id", "UNKNOWN").split("-")[0] if res_dict.get("matched_rule_id") else "GENERAL",
        str(res_dict.get("verdict")),
        str(res_dict.get("decision")),
        res_dict.get("matched_rule_id"),
        res_dict.get("query"),
        res_dict.get("reason"),
        res_dict.get("evidence_hash"),
        res_dict.get("ruleset_hash", "")
    ))
    conn.commit()
    conn.close()
    print(f"💾 Вердикт зафиксирован в Черном Ящике (SQLite): {res_dict.get('evidence_hash')[:16]}...")

if __name__ == "__main__":
    init_db()
    print(f"✅ База данных аудита запечатана и готова: {DB_PATH}")
