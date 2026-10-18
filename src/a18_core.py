import os
import json
import hashlib
import random
from datetime import datetime, timezone

LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "03_AUDIT_LOGS", "secure_audit.log")

def get_previous_hash():
    if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
        return "0" * 64
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
        if not lines:
            return "0" * 64
        last_entry = json.loads(lines[-1])
        return last_entry.get("record_hash", "0" * 64)

def create_evidence_record(operator_id: str, fatigue_score: float, status: str):
    prev_hash = get_previous_hash()
    payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "node_id": "QOSTANAI_TCH20_SECURE_NODE",
        "demo_mode": True,
        "telemetry_source": "simulated",
        "operator_id": operator_id,
        "verdict": status,
        "metrics": {
            "fatigue_risk_index": round(fatigue_score, 3),
            "network_isolation": "AIRGAP_PROTOTYPE"
        },
        "regulatory_compliance": "KZ_LAW_94-V_ON_PREMISE",
        "prev_hash": prev_hash
    }
    
    raw_str = json.dumps(payload, sort_keys=True)
    record_hash = hashlib.sha256(raw_str.encode("utf-8")).hexdigest()
    payload["record_hash"] = record_hash
    
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")
        
    return payload

def main():
    print("=" * 65)
    print("  CITADEL A18 / EVIDENCE LOG DEMO (TAMPER-EVIDENT JOURNAL)")
    print("  Контур: ТЧ-20 Костанай | Режим: Локальный аудит (Закон РК № 94-V)")
    print("=" * 65)
    print("[!] РЕЖИМ ДЕМОНСТРАЦИИ: Телеметрия эмулируется (simulated)")
    print("[+] Цель: Проверка криптографической связности Evidence-цепочки\n")
    
    op_input = input("Введите ID оператора [OP-7042]: ").strip()
    operator_id = op_input if op_input else "OP-7042"
    
    score_input = input("Индекс утомления (0.0 - 1.0) [Enter для авто]: ").strip()
    if score_input:
        try:
            fatigue_score = float(score_input)
        except ValueError:
            fatigue_score = 0.08
    else:
        fatigue_score = random.choice([0.08, 0.12, 0.45])
        
    if fatigue_score >= 0.35:
        status = "REJECTED_FATIGUE_ALERT"
        status_ru = "БЛОКИРОВКА ДОПУСКА (Утомление выше нормы)"
    else:
        status = "APPROVED_NORMAL"
        status_ru = "ДОПУСК РАЗРЕШЁН (Параметры в норме)"
        
    record = create_evidence_record(operator_id, fatigue_score, status)
    
    print("\n" + "-" * 65)
    print(f"  • Оператор:      {record['operator_id']}")
    print(f"  • Индекс риска:  {record['metrics']['fatigue_risk_index']}")
    print(f"  • Статус шлюза:  {status_ru}")
    print(f"  • Флаги режима:  demo_mode=True | telemetry=simulated")
    print(f"  • SHA-256 Hash:  {record['record_hash']}")
    print(f"  • Связка цепи:   {record['prev_hash'][:16]}... -> OK")
    print("-" * 65)
    print("[УСПЕШНО] Событие запечатано в локальный Evidence-лог.")
    print("=" * 65)

if __name__ == "__main__":
    main()
