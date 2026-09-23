#!/usr/bin/env python3
import json
import os
import sys

CONFIG_PATH = os.path.expanduser('~/AntiVavilon/a18_rules_config.json')

def load_rules():
    if not os.path.exists(CONFIG_PATH):
        print(f"❌ Ошибка: Файл правил не найден по пути {CONFIG_PATH}")
        return None
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def run_verification_gate(rule_id: str, is_compliant: bool, evidence_details: str):
    data = load_rules()
    if not data:
        return
    
    rule = next((r for r in data.get('rules', []) if r['rule_id'] == rule_id), None)
    if not rule:
        print(f"⚠️ Правило {rule_id} отсутствует в реестре A18 Gate.")
        return

    status_icon = "✅ PASSED" if is_compliant else "❌ REJECTED"
    print("=" * 60)
    print(f"🛡️  A18 VERIFICATION GATE | СТАТУС: {status_icon}")
    print("=" * 60)
    print(f"ID Правила  : {rule['rule_id']}")
    print(f"Категория   : {rule['category']}")
    print(f"Сценарий    : {rule['condition']}")
    print(f"Требование  : {rule['directive']}")
    print(f"Запрет      : {rule['prohibition']}")
    print(f"Факт (Input): {evidence_details}")
    print(f"Эталон (Req): {rule['evidence_gate']}")
    print("=" * 60)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        rid = sys.argv[1]
        status = sys.argv[2].lower() in ['true', '1', 'pass']
        details = " ".join(sys.argv[3:]) if len(sys.argv) > 3 else "Ручной ввод"
        run_verification_gate(rid, status, details)
    else:
        run_verification_gate("PIPE-01", False, "Обнаружен отогрев задвижки паяльной лампой")
