import os
import sys
import json
import hashlib

LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "03_AUDIT_LOGS", "secure_audit.log")

def verify_chain():
    print("=" * 65, flush=True)
    print("  ПРОВЕРКА НЕИЗМЕНЯЕМОСТИ РЕЕСТРА ДОКАЗАТЕЛЬСТВ CITADEL A18", flush=True)
    print("=" * 65, flush=True)
    if not os.path.exists(LOG_FILE):
        print("[-] Реестр отсутствует или пуст.", flush=True)
        return 1

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"[-] Ошибка доступа к файлу реестра: {e}", flush=True)
        return 1

    if not lines:
        print("[-] Реестр пуст.", flush=True)
        return 0

    prev_hash = "0" * 64
    for idx, line in enumerate(lines, 1):
        try:
            data = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"[-] БИТАЯ ЗАПИСЬ JSON в строке #{idx}: {e}", flush=True)
            return 1

        expected_prev = data.get("prev_hash")
        stored_hash = data.get("record_hash")

        if expected_prev != prev_hash:
            print(f"[-] ОШИБКА ЦЕПОЧКИ в блоке #{idx}! Нарушена связность.", flush=True)
            return 1

        temp_data = dict(data)
        del temp_data["record_hash"]
        calculated_hash = hashlib.sha256(json.dumps(temp_data, sort_keys=True).encode("utf-8")).hexdigest()

        if calculated_hash != stored_hash:
            print(f"[-] ПОДЛОГ ДАННЫХ в блоке #{idx}! Хэш не сходится.", flush=True)
            return 1

        status = data.get("verdict", data.get("metrics", {}).get("airgap_status", "N/A"))
        print(f"[+] Блок #{idx} | Статус: {status:<24} | Хэш: {stored_hash[:16]}... | ОК", flush=True)
        prev_hash = stored_hash

    print("\n[РЕЗУЛЬТАТ] Целостность доказана. Все события запечатаны криптографически.", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(verify_chain())
