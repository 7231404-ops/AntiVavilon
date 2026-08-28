import json
import sqlite3
import subprocess
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).parent.parent.parent
DB_PATH = BASE_DIR / "a18_audit_log.db"
RULES_PATH = BASE_DIR / "rules" / "frozen_rules_v1.json"
MANIFEST_PATH = BASE_DIR / "MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256"

def run_auto_mining():
    if not DB_PATH.exists() or not RULES_PATH.exists():
        print("⚠️ Ненайдены необходимые БД или файл правил.")
        return

    # 1. Считываем спорные запросы из базы
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, query, reason FROM audit_logs WHERE verdict = 'UNVERIFIED'")
    unverified_records = cursor.fetchall()
    conn.close()

    if not unverified_records:
        print("✅ Нет спорных запросов (UNVERIFIED) для майнинга новых правил.")
        return

    print(f"🔍 Найдено спорных инцидентов для авто-обучения: {len(unverified_records)}")

    # 2. Загружаем текущие правила
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        rules_data = json.load(f)

    new_rules_added = 0

    # 3. Алгоритмический разбор и авто-генерация новых защитных правил
    for rec_id, query, reason in unverified_records:
        if not query:
            continue
        
        # Пример авто-экстракции паттерна: берем длинные ключевые слова из запроса
        words = [w.lower() for w in query.split() if len(w) > 4]
        if not words:
            continue

        candidate_rule_id = f"AUTO-GEN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{rec_id}"
        
        # Проверяем, нет ли уже такого правила
        existing_ids = [r["id"] for r in rules_data.get("rules", [])]
        if candidate_rule_id in existing_ids:
            continue

        new_rule = {
            "id": candidate_rule_id,
            "domain": "AUTO_DISCOVERED",
            "description": f"Автоматически сформированное правило на основе инцидента #{rec_id}",
            "forbidden_phrases": [words[0]],  # Захватываем ключевой паттерн
            "required_anchors": [],
            "action": "REJECT",
            "reason": f"Блокировка по авто-сформированному правилу (паттерн: '{words[0]}')"
        }

        rules_data["rules"].append(new_rule)
        new_rules_added += 1

    if new_rules_added > 0:
        # 4. Сохраняем обновленные правила
        rules_data["ruleset_version"] = f"0.8-auto-{datetime.now().strftime('%Y%m%d')}"
        with open(RULES_PATH, "w", encoding="utf-8") as f:
            json.dump(rules_data, f, ensure_ascii=False, indent=2)

        print(f"⚡ Успешно сгенерировано и интегрировано новых правил: {new_rules_added}")

        # 5. Переподписываем Манифест
        cmd = f"sha256sum modules/a18_adapters/*.py rules/*.json app.py Dockerfile a18_start.sh a18_watchdog.sh a18_backup.sh > {MANIFEST_PATH}"
        subprocess.run(cmd, shell=True, check=True)
        print("🔒 Манифест автоматически обновлен и запечатан новым SHA-256!")
    else:
        print("ℹ️ Новых паттернов для формирования правил не выявлено.")

if __name__ == "__main__":
    run_auto_mining()
