#!/usr/bin/env python3
import sqlite3
import hashlib
import json
import os
import sys

DB_PATH = os.environ.get("ANTIVAVILON_DB", os.path.expanduser("~/AntiVavilon/a18_ledger.db"))

def calculate_chain_hash(prev_hash, fingerprint, proof_no, memory_id):
    raw = f"{prev_hash}:{memory_id}:{proof_no}:{fingerprint}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def process_gate(memory_id, evidence_input):
    # Универсальный парсинг: путь к файлу или сырая строка JSON
    evidence_data = None
    if os.path.exists(evidence_input):
        try:
            with open(evidence_input, "r", encoding="utf-8") as f:
                evidence_data = json.load(f)
        except Exception as e:
            print(f"❌ Битый JSON в файле: {e}")
            return False
    else:
        try:
            evidence_data = json.loads(evidence_input)
        except Exception:
            print(f"❌ Файл evidence не найден и не является валидным JSON: {evidence_input[:60]}...")
            return False

    if evidence_data.get("returncode") != 0:
        print(f"⛔ GATE REJECTED: returncode = {evidence_data.get('returncode')} (ожидался 0)")
        return False

    fp = evidence_data.get("fingerprint")
    if not fp:
        raw_cmd = f"{evidence_data.get('command')}:{evidence_data.get('stdout')}:{evidence_data.get('returncode')}"
        fp = hashlib.sha256(raw_cmd.encode("utf-8")).hexdigest()

    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT status, proof_count FROM self_learning_memory WHERE id = ?", (memory_id,))
        mem_row = cursor.fetchone()
        if not mem_row:
            print(f"❌ Запись памяти ID {memory_id} не найдена!")
            return False

        current_status, current_proofs = mem_row

        cursor.execute("SELECT id FROM learning_evidence WHERE fingerprint = ?", (fp,))
        if cursor.fetchone():
            print("⛔ GATE REJECTED: Дубликат Evidence!")
            return False

        cursor.execute("SELECT chain_hash FROM learning_evidence WHERE chain_hash IS NOT NULL ORDER BY id DESC LIMIT 1;")
        last_chain = cursor.fetchone()
        prev_hash = last_chain[0] if last_chain and last_chain[0] else "GENESIS_BLOCK"

        new_proof_no = current_proofs + 1
        chain_hash = calculate_chain_hash(prev_hash, fp, new_proof_no, memory_id)

        if current_status == "RECORDED":
            new_status = "VERIFIED"
        elif current_status in ("VERIFIED", "LEARNED"):
            new_status = "LEARNED"
        else:
            print(f"❌ Неизвестный статус: {current_status}")
            return False

        # 1. Фиксация доказательства
        cursor.execute("""
            INSERT INTO learning_evidence (memory_id, proof_no, command, stdout, stderr, returncode, fingerprint, timestamp, prev_hash, chain_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (memory_id, new_proof_no, evidence_data.get("command"), evidence_data.get("stdout"), evidence_data.get("stderr"), evidence_data.get("returncode"), fp, evidence_data.get("timestamp"), prev_hash, chain_hash))

        # 2. Обновление FSM
        cursor.execute("""
            UPDATE self_learning_memory SET status = ?, proof_count = ?, evidence_payload = ? WHERE id = ?
        """, (new_status, new_proof_no, json.dumps(evidence_data, ensure_ascii=False), memory_id))

        # 3. Атомарное обновление головы цепи
        cursor.execute("INSERT OR REPLACE INTO chain_meta (key, value) VALUES ('chain_head', ?);", (chain_hash,))

        # 4. Аудит события
        cursor.execute("""
            INSERT INTO audit_log (event_type, target_id, actor, old_value, new_value, comment)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("GATE_PASS", memory_id, "learning_gate.py:v1.3", current_status, new_status, f"Hash: {chain_hash[:12]}"))

        conn.commit()
        print(f"✅ GATE v1.3 CHAIN PASSED: ID {memory_id} | Proof #{new_proof_no} | {current_status} ➔ {new_status} | ChainHash: {chain_hash[:12]}...")
        return True
    except sqlite3.Error as e:
        print(f"❌ SQLite Error: {e}")
        if conn: conn.rollback()
        return False
    finally:
        if conn: conn.close()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: learning_gate.py <memory_id> <path_to_evidence.json|raw_json>")
        sys.exit(1)
    success = process_gate(int(sys.argv[1]), sys.argv[2])
    sys.exit(0 if success else 1)
