#!/usr/bin/env python3
import os
import sys
import json
import shutil
import sqlite3
import tempfile
import subprocess
from datetime import datetime, timezone

def run_self_test(record_audit=False):
    print("→ AntiVavilon Gate Self-Test v1.3 (Строгая песочница)")
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"  Время: {now_iso}\n")

    home = os.path.expanduser("~")
    live_db = os.path.join(home, "AntiVavilon/a18_ledger.db")
    gate_script = os.path.join(home, "AntiVavilon/scripts/learning_gate.py")

    sandbox_dir = tempfile.mkdtemp(prefix="antivavilon_gate_test_")
    test_db = os.path.join(sandbox_dir, "test_ledger.db")

    try:
        shutil.copy(live_db, test_db)

        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()

        # Создаем полноценную тестовую запись согласно схеме
        cursor.execute("""
            INSERT INTO self_learning_memory (
                task_type, input_prompt, execution_result, success_score, reflection_insight, status, proof_count
            ) VALUES (
                'SYNTHETIC_TEST', 'Self-Test Prompt', 'Test execution payload', 100, 'Self-test reflection insight', 'RECORDED', 0
            );
        """)
        test_mem_id = cursor.lastrowid
        conn.commit()
        conn.close()

        env = os.environ.copy()
        env["ANTIVAVILON_DB"] = test_db

        results = {}

        # 1. Валидное доказательство
        payload_valid = json.dumps({
            "command": "self_test_success.sh",
            "stdout": "SELF_TEST_OK",
            "stderr": "",
            "returncode": 0,
            "timestamp": now_iso
        })
        res1 = subprocess.run(["python3", gate_script, str(test_mem_id), payload_valid], capture_output=True, text=True, env=env)
        results["VALID_SUCCESS"] = (res1.returncode == 0 and "GATE v1.3 CHAIN PASSED" in res1.stdout)
        print("  [1/4] Валидный evidence:", "✅ PASS" if results["VALID_SUCCESS"] else f"❌ FAIL ({res1.stderr or res1.stdout})")

        # 2. Дубликат fingerprint
        res2 = subprocess.run(["python3", gate_script, str(test_mem_id), payload_valid], capture_output=True, text=True, env=env)
        results["DUPLICATE_REJECT"] = (res2.returncode != 0 and "Дубликат Evidence" in res2.stdout)
        print("  [2/4] Дубликат fingerprint:", "✅ PASS" if results["DUPLICATE_REJECT"] else "❌ FAIL")

        # 3. returncode != 0
        payload_fail = json.dumps({
            "command": "self_test_fail.sh",
            "stdout": "",
            "stderr": "Error",
            "returncode": 1,
            "timestamp": now_iso
        })
        res3 = subprocess.run(["python3", gate_script, str(test_mem_id), payload_fail], capture_output=True, text=True, env=env)
        results["BAD_RETURNCODE"] = (res3.returncode != 0 and "returncode = 1" in res3.stdout)
        print("  [3/4] returncode ≠ 0:", "✅ PASS" if results["BAD_RETURNCODE"] else "❌ FAIL")

        # 4. Битый JSON
        res4 = subprocess.run(["python3", gate_script, str(test_mem_id), "{broken_json:"], capture_output=True, text=True, env=env)
        results["BAD_JSON"] = (res4.returncode != 0)
        print("  [4/4] Битый JSON:", "✅ PASS" if results["BAD_JSON"] else "❌ FAIL")

        all_passed = all(results.values())
        print("\n" + "=" * 50)
        if all_passed:
            print("✅ SELF-TEST PASSED — все 4 сценария закрыты в песочнице на 100%")
            if record_audit:
                try:
                    with sqlite3.connect(live_db) as lc:
                        lc.execute(
                            "INSERT INTO self_test_log (actor, scenarios_passed, scenarios_total, sandbox, comment) "
                            "VALUES (?, ?, ?, ?, ?)",
                            ("gate_self_test.py:v1.3", 4, 4, 1, "All 4 scenarios passed in sandbox")
                        )
                        lc.commit()
                    print("📝 Результат теста зафиксирован в self_test_log.")
                except Exception as e:
                    print(f"⚠️ Ошибка записи в self_test_log: {e}", file=sys.stderr)
        else:
            print("❌ SELF-TEST FAILED — выявлены ошибки сценариев")
        return all_passed

    finally:
        shutil.rmtree(sandbox_dir)

if __name__ == "__main__":
    record_flag = ("--record-audit" in sys.argv) or (os.environ.get("RECORD_AUDIT") == "1")
    success = run_self_test(record_audit=record_flag)
    sys.exit(0 if success else 1)
