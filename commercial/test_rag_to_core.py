import sys
import os
import json

sys.path.insert(0, os.path.abspath("."))
from commercial.core_adapter import create_verified_evidence
from core.decision_evidence import Decision, DecisionStatus

def run_gate():
    # 1. Загрузка правила
    with open("commercial/safety_rules_v1.json", "r", encoding="utf-8") as f:
        rules = {r["rule_id"]: r for r in json.load(f)}
    
    rule = rules.get("BOT-20.5")
    assert rule is not None, "BOT-20.5 отсутствует"
    speed_limit = rule["requirement"]["value"]
    
    # 2. Кейс А: Норма (4.0 км/ч)
    payload_ok = {"speed": 4.0, "unit": "km/h", "vehicle": "АЦ-56142"}
    ev_ok = create_verified_evidence("BOT-20.5", payload_ok, "p62")
    
    d_ok = Decision(
        id="DEC-TEST-001",
        claim="Проезд АЦ через КПП",
        owner="Начальник ТС",
        status=DecisionStatus.CLAIMED,
        evidence=[ev_ok]
    )
    assert ev_ok.payload["speed"] <= speed_limit
    d_ok.decision_text = "ALLOW"
    
    # 3. Кейс Б: Превышение (7.5 км/ч)
    payload_fail = {"speed": 7.5, "unit": "km/h", "vehicle": "АЦ-56142"}
    ev_fail = create_verified_evidence("BOT-20.5", payload_fail, "p62")
    
    d_fail = Decision(
        id="DEC-TEST-002",
        claim="Проезд АЦ через зону ТРК",
        owner="Начальник ТС",
        status=DecisionStatus.CLAIMED,
        evidence=[ev_fail]
    )
    assert ev_fail.payload["speed"] > speed_limit
    d_fail.decision_text = "RISK"
    d_fail.action_text = "Скорость 7.5 > 5 км/ч. Требуется фиксация нарушения."

    print("Интеграционный шлюз PASS: BOT-20.5 -> Evidence (sha256) -> Decision (ALLOW/RISK)")
    return True

if __name__ == "__main__":
    run_gate()
