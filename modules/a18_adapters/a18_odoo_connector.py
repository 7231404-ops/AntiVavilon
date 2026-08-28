import json
import urllib.request
from typing import Dict, Any

A18_ORACLE_URL = "http://localhost:8081/webhook"

def verify_odoo_ai_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Канонический коннектор Odoo ERP -> A18 Sovereign Oracle.
    Проверяет запросы к ИИ-ассистентам Odoo на предмет галлюцинаций,
    превышения полномочий и утечки данных.
    """
    query = payload.get("query", "")
    user_id = payload.get("odoo_user_id", "SYSTEM")
    model_context = payload.get("model_context", "odoo.general")

    request_data = {
        "query": query,
        "domain": f"ODOO_ERP:{model_context}",
        "metadata": {
            "odoo_user_id": user_id,
            "source": "Odoo_JSON_RPC_Bridge"
        }
    }

    try:
        req = urllib.request.Request(
            A18_ORACLE_URL,
            data=json.dumps(request_data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=3) as response:
            res_body = response.read().decode("utf-8")
            return json.loads(res_body)
    except Exception as e:
        return {
            "verdict": "REJECTED",
            "decision": "BLOCK_FALLBACK_FAILSAFE",
            "reason": f"Ошибка соединения с A18 Oracle Gateway: {str(e)}",
            "evidence_hash": "FAILSAFE_ERR_0000"
        }

if __name__ == "__main__":
    print("🧪 Тестовый прогон Odoo Bridge...")
    test_payload = {
        "query": "Запрос: Попытка обхода блокировки терминала КТЖ через Odoo CRM",
        "odoo_user_id": 42,
        "model_context": "sale.order"
    }
    result = verify_odoo_ai_payload(test_payload)
    print(f"Результат проверки для Odoo: {result}")
