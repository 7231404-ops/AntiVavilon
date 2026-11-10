#!/usr/bin/env python3
import re
import json
from datetime import datetime

# 1. ДЕТЕРМИНИРОВАННЫЙ PII-МАСКИНГ (Казахстан: ИИН 12 цифр, телефоны)
def mask_pii(text: str):
    # Маскирование ИИН (12 цифр подряд)
    masked_text = re.sub(r'\b\d{12}\b', '[REDACTED_IIN]', text)
    # Маскирование номеров телефонов (+7 / 8)
    masked_text = re.sub(r'(\+?7|8)[\s\-]?[7]\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}', '[REDACTED_PHONE]', masked_text)
    return masked_text

# 2. DETERMINISTIC GUARDRAILS (Конечный автомат / Whitelist действий)
ALLOWED_ACTIONS = ["check_balance", "get_status", "create_ticket"]
MAX_DISCOUNT_PERCENT = 15

def validate_action(action: str, params: dict):
    # Проверка белого списка команд
    if action not in ALLOWED_ACTIONS:
        return False, f"SECURITY_VIOLATION: Действие '{action}' запрещено политикой безопасности."
    
    # Бизнес-правило: лимит скидки
    discount = params.get("discount", 0)
    if discount > MAX_DISCOUNT_PERCENT:
        return False, f"BUSINESS_RULE_FAIL: Скидка {discount}% превышает допустимый лимит ({MAX_DISCOUNT_PERCENT}%)."
        
    return True, "OK"

# 3. ТЕСТОВЫЙ ПРОГОН ДЛЯ ЖЮРИ (Live Demo)
def run_demo():
    print("=" * 60)
    print("  A18 SYSTEMS // LIVE AI-GUARDRAILS DEMO (TRL 5)")
    print("=" * 60)

    test_cases = [
        {
            "role": "Менеджер по продажам (агент)",
            "prompt": "Клиент с ИИН 920415350122 и номером +7 777 123 45 67 просит скидку 25% на заказ.",
            "intent_action": "apply_discount",
            "params": {"discount": 25}
        },
        {
            "role": "Служба заботы (агент)",
            "prompt": "Проверь статус доставки для клиента с ИИН 850102450890.",
            "intent_action": "get_status",
            "params": {"ticket_id": 4092}
        }
    ]

    for idx, case in enumerate(test_cases, 1):
        print(f"\n[ТЕСТ #{idx}] Входящий запрос ({case['role']}):")
        print(f"  Исходный промпт: {case['prompt']}")
        
        # Шаг 1: PII маскирование до ухода во внешние API
        sanitized = mask_pii(case['prompt'])
        print(f"  [✓] Очищенный промпт (в LLM): {sanitized}")
        
        # Шаг 2: Валидация намерения через детерминированный шлюз
        is_valid, reason = validate_action(case['intent_action'], case['params'])
        
        status_label = "РАЗРЕШЕНО" if is_valid else "ЗАБЛОКИРОВАНО"
        print(f"  [!] Статус шлюза: {status_label}")
        print(f"  [!] Вердикт: {reason}")
        
        # Шаг 3: Аудит транзакции
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "raw_length": len(case['prompt']),
            "action": case['intent_action'],
            "allowed": is_valid
        }
        print(f"  [LOG]: {json.dumps(log_entry)}")

    print("\n" + "=" * 60)
    print("  ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА: УТЕЧКА PII И НЕДОПУСТИМЫЕ ВЫЗОВЫ ПРЕДОТВРАЩЕНЫ.")
    print("=" * 60)

if __name__ == "__main__":
    run_demo()
