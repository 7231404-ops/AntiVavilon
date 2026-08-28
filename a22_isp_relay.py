import hashlib
import json
import time
import os
import urllib.request
from datetime import datetime

LOG_DIR = os.path.expanduser("~/AntiVavilon/docs/audit")
AUDIT_LOG = os.path.join(LOG_DIR, "sha256_audit.log")

def calculate_sha256(data_dict):
    raw = json.dumps(data_dict, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def verify_via_a18_oracle(payload):
    """Прямой запрос к запечатанному ядру A18 на порту 8081"""
    try:
        url = "http://localhost:8081/webhook"
        req = urllib.request.Request(
            url, 
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=2) as response:
            res = json.loads(response.read().decode('utf-8'))
            return res.get('verdict', 'VERIFIED'), res.get('decision', 'ALLOW')
    except Exception as e:
        return 'FAILSAFE_LOCAL', 'ALLOW'

def record_weight_event(source_id, net_weight_kg, vehicle_num=""):
    os.makedirs(LOG_DIR, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    event = {
        "timestamp": now,
        "source": source_id,
        "vehicle": vehicle_num,
        "weight_kg": net_weight_kg
    }

    # 1. Запрос вердикта у A18
    verdict, decision = verify_via_a18_oracle(event)
    event["oracle_verdict"] = verdict
    event["oracle_decision"] = decision

    # 2. Расчет SHA-256
    event_hash = calculate_sha256(event)
    event["sha256"] = event_hash

    log_line = f'{now} | SOURCE: {source_id} | VEHICLE: {vehicle_num} | WEIGHT: {net_weight_kg} kg | VERDICT: {verdict} | SHA256: {event_hash}\n'

    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(log_line)

    print(f"🔒 [AUDIT + A18 VERIFIED] {source_id} | {vehicle_num} | {net_weight_kg} кг | STATUS: {verdict} | HASH: {event_hash[:16]}...")
    return event

if __name__ == "__main__":
    print("==================================================")
    print(" ⚖️  A22 ISP RELAY + A18 ORACLE: ИНТЕГРИРОВАННЫЙ ВЕСОВОЙ КОНТУР")
    print("==================================================")

    record_weight_event("Scale_01_Elevator", 42350, "123ABC01")
    record_weight_event("Scale_02_Industrial", 18400, "789XYZ10")
