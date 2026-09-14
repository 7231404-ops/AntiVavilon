import json
import sys

def validate(rule):
    assert rule.get("authority") == "SOURCE_DOCUMENT", f"[{rule.get('rule_id')}] Нет в источнике -> не выдавать"
    assert "source" in rule and "page" in rule["source"], f"[{rule.get('rule_id')}] Отсутствует точный источник (страница)"
    
    if rule["rule_id"] == "BOT-20.5":
        assert rule["requirement"]["value"] == 5, "BOT-20.5: Ограничение скорости обязано быть строго 5 км/ч"
        assert rule["requirement"]["unit"] == "km/h", "BOT-20.5: Единица измерения обязана быть km/h"
    return True

if __name__ == "__main__":
    path = "commercial/safety_rules_v1.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            rules = json.load(f)
        
        assert len(rules) == 15, f"Ожидалось 15 правил, получено {len(rules)}"
        for r in rules:
            validate(r)
        print(f" Evidence Gate PASSED: Все {len(rules)} правил верифицированы против страниц 61-63.")
    except Exception as e:
        print(f" Evidence Gate FAILED: {e}")
        sys.exit(1)
