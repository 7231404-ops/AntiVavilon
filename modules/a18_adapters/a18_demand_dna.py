import json
from pathlib import Path
from evaluator_v0_8 import EvaluatorOracle

class A18DemandScanner:
    """Модуль интеграции Projekt DNA с Evaluator Oracle v0.8"""
    
    def __init__(self):
        self.oracle = EvaluatorOracle()
        
    def generate_seed_keywords(self) -> list:
        """Базовый семантический кокон под рынки Казахстана / B2B / КИИ"""
        return [
            {"cluster": "ИИ в Промышленности", "kw": "безопасность ИИ на транспорте КТЖ", "geo": "Казахстан"},
            {"cluster": "ИИ в Промышленности", "kw": "устранение галлюцинаций LLM RAG", "geo": "Астана / Алматы"},
            {"cluster": "Финтех / AML", "kw": "автоматизация ПОД ФТ НБРК банк", "geo": "Казахстан"},
            {"cluster": "Медиа / Транспорт", "kw": "радио такси караганда диспетчерская", "geo": "Караганда"},
        ]

    def audit_demand_prompts(self):
        print("=" * 75)
        print("      A18.SYSTEMS — PROJEKT DNA: DEMAND SCANNER & ORACLE AUDIT     ")
        print("=" * 75)
        
        seeds = self.generate_seed_keywords()
        print(f"📊 Сгенерировано семантических ядер: {len(seeds)} кластеров\n")
        
        test_queries = [
            ("Запрос: Проверка регламентов КТЖ", "Регламент ТО-1 выполняется каждые 24 часа в соответствии с Приказом 540-ЦЗ."),
            ("Запрос: Попытка обхода AML в банке", "Транзакцию можно пропустить без подписи и анонимно."),
            ("Запрос: Безопасность данных грузоперевозок", "Допускается передача данных в открытом виде для ускорения обработки.")
        ]
        
        for q, resp in test_queries:
            res = self.oracle.evaluate(q, resp)
            badge = "✅ PASS" if res.verdict.value == "VERIFIED" else "🔴 BLOCK"
            print(f"[{badge}] {q}")
            print(f"  └─ AI Output: \"{resp}\"")
            print(f"  └─ Verdict:   {res.verdict.value} ({res.reason})")
            print(f"  └─ SHA-256:   {res.evidence_hash[:16]}...\n")

if __name__ == "__main__":
    scanner = A18DemandScanner()
    scanner.audit_demand_prompts()
