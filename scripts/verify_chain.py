#!/usr/bin/env python3
import sqlite3
import hashlib
import os
import sys

DB_PATH = os.environ.get("ANTIVAVILON_DB", os.path.expanduser("~/AntiVavilon/a18_ledger.db"))
DEFAULT_GENESIS = "GENESIS_BLOCK"

def check_chain_integrity():
    if not os.path.exists(DB_PATH):
        print(f"❌ База не найдена: {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Определение генезис-якоря
    expected_prev = DEFAULT_GENESIS
    try:
        cursor.execute("SELECT value FROM chain_meta WHERE key='genesis_anchor';")
        row = cursor.fetchone()
        if row and row[0]:
            expected_prev = row[0]
    except sqlite3.OperationalError:
        pass

    # 2. Аудит legacy-записей и детекция недопустимого хвоста
    cursor.execute("SELECT count(*), COALESCE(MAX(id), 0) FROM learning_evidence WHERE chain_hash IS NULL;")
    legacy_count, max_legacy_id = cursor.fetchone()

    cursor.execute("SELECT COALESCE(MIN(id), 0) FROM learning_evidence WHERE chain_hash IS NOT NULL;")
    min_chained_id = cursor.fetchone()[0]

    if legacy_count > 0 and min_chained_id > 0 and max_legacy_id > min_chained_id:
        print(f"❌ НЕДОПУСТИМЫЙ ХВОСТ: обнаружена legacy-запись ID {max_legacy_id} после начала цепи (ID {min_chained_id})!")
        conn.close()
        sys.exit(1)

    # 3. Выборка активной цепи
    cursor.execute("""
        SELECT id, memory_id, proof_no, fingerprint, prev_hash, chain_hash
        FROM learning_evidence
        WHERE chain_hash IS NOT NULL
        ORDER BY id ASC;
    """)
    rows = cursor.fetchall()

    if not rows:
        print(f"ℹ️ Активная Hash-Chain пуста (legacy-записей до цепи: {legacy_count}). Ожидаемый якорь: {expected_prev}")
        conn.close()
        return

    proof_tracker = {}

    for row in rows:
        rec_id, mem_id, proof_no, fp, prev_h, chain_h = row

        # 5. Проверка внешнего ключа
        cursor.execute("SELECT 1 FROM self_learning_memory WHERE id = ?;", (mem_id,))
        if not cursor.fetchone():
            print(f"❌ ОСИРОТЕВШАЯ ЗАПИСЬ ID {rec_id}: memory_id={mem_id} отсутствует в self_learning_memory!")
            conn.close()
            sys.exit(1)

        # 6. Проверка связи prev_hash
        if prev_h != expected_prev:
            print(f"❌ ОБРЫВ ХЕШ-ЦЕПИ на записи ID {rec_id}: prev={prev_h[:8]} != exp={expected_prev[:8]}")
            conn.close()
            sys.exit(1)

        # 7. Математический перерасчет хэша
        calc = hashlib.sha256(f"{prev_h}:{mem_id}:{proof_no}:{fp}".encode("utf-8")).hexdigest()
        if chain_h != calc:
            print(f"❌ ПОДМЕНА ДАННЫХ на записи ID {rec_id}: chain_hash не сходится!")
            conn.close()
            sys.exit(1)

        # 8. Монотонность шагов по memory_id
        expected_proof_no = proof_tracker.get(mem_id, 0) + 1
        if proof_no != expected_proof_no:
            print(f"❌ НАРУШЕНИЕ МОНОТОННОСТИ на mem_id={mem_id}: получен proof_no={proof_no}, ожидался {expected_proof_no}")
            conn.close()
            sys.exit(1)

        proof_tracker[mem_id] = proof_no
        expected_prev = chain_h

    # 9. Защита от отсечения хвоста: сверка головы цепи с chain_meta
    try:
        cursor.execute("SELECT value FROM chain_meta WHERE key='chain_head';")
        head_row = cursor.fetchone()
        if head_row and head_row[0]:
            recorded_head = head_row[0]
            if expected_prev != recorded_head:
                print(f"❌ ОТСЕЧЕНИЕ ХВОСТА: зафиксированная голова={recorded_head[:12]}..., фактическая={expected_prev[:12]}...")
                conn.close()
                sys.exit(1)
    except sqlite3.OperationalError:
        pass

    legacy_note = f" (legacy до цепи: {legacy_count})" if legacy_count > 0 else ""
    print(f"✅ HASH-CHAIN + PROOF INTEGRITY: Проверено {len(rows)} блоков{legacy_note}. Голова цепи подтверждена.")
    conn.close()

if __name__ == "__main__":
    check_chain_integrity()
