#!/usr/bin/env python3
"""
AntiVavilon Evidence & Audit Rotator v1.3
Архивирует старые пруфы в JSON и очищает устаревший аудит с автоопределением схемы.
"""

import sqlite3
import json
import os
import sys
from datetime import datetime, timezone, timedelta

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_ledger.db")

def rotate():
    if not os.path.exists(DB_PATH):
        print(f"❌ База не найдена: {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Создание архивной таблицы
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_evidence_archive (
            id INTEGER PRIMARY KEY,
            memory_id INTEGER NOT NULL,
            proof_no INTEGER NOT NULL,
            archived_payload TEXT NOT NULL,
            fingerprint TEXT NOT NULL,
            chain_hash TEXT,
            archived_at TEXT NOT NULL
        );
    """)

    # 2. Архивирование избыточных пруфов (оставляем последние 5 на каждый memory_id)
    cursor.execute("SELECT DISTINCT memory_id FROM learning_evidence;")
    memory_ids = [row[0] for row in cursor.fetchall()]
    archived_count = 0

    for m_id in memory_ids:
        cursor.execute("""
            SELECT id, proof_no, command, stdout, stderr, returncode, timestamp, fingerprint, chain_hash
            FROM learning_evidence
            WHERE memory_id = ?
            ORDER BY proof_no DESC;
        """, (m_id,))
        rows = cursor.fetchall()

        if len(rows) > 5:
            to_archive = rows[5:]
            now_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            for r in to_archive:
                rec_id, p_no, cmd, out, err, rc, ts, fp, ch_hash = r
                payload_dict = {
                    "command": cmd,
                    "stdout": out,
                    "stderr": err,
                    "returncode": rc,
                    "timestamp": ts
                }
                archived_json = json.dumps(payload_dict, ensure_ascii=False)

                cursor.execute("""
                    INSERT INTO learning_evidence_archive 
                    (id, memory_id, proof_no, archived_payload, fingerprint, chain_hash, archived_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                """, (rec_id, m_id, p_no, archived_json, fp, ch_hash, now_ts))

                cursor.execute("DELETE FROM learning_evidence WHERE id = ?;", (rec_id,))
                archived_count += 1

    # 3. Автоопределение колонки даты в audit_log и ротация старше 90 дней
    cursor.execute("PRAGMA table_info(audit_log);")
    audit_cols = [col[1] for col in cursor.fetchall()]
    
    time_col = None
    for candidate in ["timestamp", "created_at", "created_ts", "date", "created"]:
        if candidate in audit_cols:
            time_col = candidate
            break

    pruned_audit = 0
    if time_col:
        cutoff_date = (datetime.now(timezone.utc) - timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
        cursor.execute(f"""
            DELETE FROM audit_log
            WHERE {time_col} < ?
              AND event_type NOT IN ('GATE_PASS', 'SELF_TEST_PASSED', 'SELF_TEST_FAILED', 'INTEGRITY_BREACH');
        """, (cutoff_date,))
        pruned_audit = cursor.rowcount
    else:
        print(f"⚠️ Колонка времени в audit_log не найдена среди {audit_cols}. Очистка аудита пропущена.")

    conn.commit()
    conn.close()

    print(f"✅ Ротация завершена: архивировано {archived_count} пруфов, удалено {pruned_audit} старых записей аудита.")

if __name__ == "__main__":
    rotate()
