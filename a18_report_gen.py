#!/usr/bin/env python3
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

def sha256_hash(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

class EvidenceReportBuilder:
    def __init__(self, pilot_id: str, object_name: str, hypothesis_text: str):
        self.meta = {
            "pilot_id": pilot_id,
            "object_name": object_name,
            "hypothesis": hypothesis_text,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "standard": "A18 Hard Truth Framework (TRL 6)"
        }
        self.facts = []
        self.calculations = []
        self.loss_zones = []
        self.hypotheses = []
        self.chain_hashes = []
        self.last_hash = "GENESIS_000000000000000000000000000000000000000000000000000000000000"

    def add_event(self, source_id: str, timestamp: str, event_data: dict, verified_by_source: bool = True):
        payload = json.dumps(event_data, sort_keys=True)
        raw_to_hash = f"{payload}|{timestamp}|{source_id}|{self.last_hash}"
        current_hash = sha256_hash(raw_to_hash)
        
        event_record = {
            "source_id": source_id,
            "timestamp": timestamp,
            "data": event_data,
            "prev_hash": self.last_hash,
            "event_hash": current_hash,
            "verified": verified_by_source
        }
        self.last_hash = current_hash
        self.chain_hashes.append(current_hash)
        return event_record

    def add_fact(self, fact_id: str, title: str, source: str, event_ref: str, details: str):
        self.facts.append({
            "type": "FACT",
            "id": fact_id,
            "title": title,
            "source": source,
            "event_ref": event_ref,
            "details": details
        })

    def add_calculation(self, calc_id: str, title: str, formula: str, value: float, unit: str, base_facts: list):
        self.calculations.append({
            "type": "CALCULATION",
            "id": calc_id,
            "title": title,
            "formula": formula,
            "value": value,
            "unit": unit,
            "base_facts": base_facts
        })

    def add_loss_zone(self, zone_id: str, title: str, proven_loss: float, unit: str, evidence_chain: list, corrective_action: str):
        self.loss_zones.append({
            "type": "LOSS_ZONE",
            "id": zone_id,
            "title": title,
            "proven_loss": proven_loss,
            "unit": unit,
            "evidence_chain": evidence_chain,
            "corrective_action": corrective_action
        })

    def add_hypothesis(self, hyp_id: str, title: str, status: str, boundary_limitation: str):
        self.hypotheses.append({
            "type": "HYPOTHESIS",
            "id": hyp_id,
            "title": title,
            "status": status,  # UNVERIFIED, CONFIRMED, REFUTED
            "boundary_limitation": boundary_limitation
        })

    def generate(self, out_dir="."):
        report_data = {
            "meta": self.meta,
            "integrity": {
                "events_count": len(self.chain_hashes),
                "genesis_hash": self.chain_hashes[0] if self.chain_hashes else None,
                "latest_hash": self.last_hash
            },
            "facts": self.facts,
            "calculations": self.calculations,
            "loss_zones": self.loss_zones,
            "hypotheses": self.hypotheses
        }
        
        raw_json = json.dumps(report_data, indent=2, ensure_ascii=False)
        report_hash = sha256_hash(raw_json)
        report_data["meta"]["report_sha256"] = report_hash

        json_path = os.path.join(out_dir, "evidence_report.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        md_path = os.path.join(out_dir, "evidence_report.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(self._render_markdown(report_data, report_hash))

        return json_path, md_path, report_hash

    def _render_markdown(self, data, report_hash):
        m = data["meta"]
        i = data["integrity"]
        md = f"""# ИТОГОВЫЙ ДОКАЗАТЕЛЬНЫЙ ОТЧЁТ (EVIDENCE REPORT)
**Объект:** {m['object_name']}  
**Программа пилота:** {m['pilot_id']}  
**Дата фиксации:** {m['generated_at']}  
**Контрольная сумма отчёта (SHA-256):** `{report_hash}`  
**Цепочка доказательств (Data Provenance):** `{i['latest_hash']}` (Всего событий: {i['events_count']})

---

### 1. Проверяемая гипотеза пилота
> {m['hypothesis']}

---

### 2. Подтверждённые ФАКТЫ (FACT)
*Первичные события, зафиксированные без промежуточной модификации:*

"""
        for f in data["facts"]:
            md += f"- **[{f['id']}] {f['title']}**\n"
            md += f"  - *Источник:* `{f['source']}` | *Событие:* `{f['event_ref']}`\n"
            md += f"  - *Детали:* {f['details']}\n\n"

        md += """---

### 3. РАСЧЁТЫ (CALCULATION)
*Показатели, рассчитанные строго по формулам на базе зафиксированных фактов:*

"""
        for c in data["calculations"]:
            md += f"- **[{c['id']}] {c['title']}:** `{c['value']} {c['unit']}`\n"
            md += f"  - *Формула:* `{c['formula']}`\n"
            md += f"  - *Опорные факты:* {', '.join(c['base_facts'])}\n\n"

        md += """---

### 4. ВЫЯВЛЕННЫЕ ЗОНЫ ПОТЕРЬ (LOSS ZONE)
*Доказанные управленческие и эксплуатационные разрывы:*

"""
        for l in data["loss_zones"]:
            md += f"- **[{l['id']}] {l['title']}**\n"
            md += f"  - **Доказанный объём потерь:** `{l['proven_loss']} {l['unit']}`\n"
            md += f"  - *Опорная цепочка доказательств:* {', '.join(l['evidence_chain'])}\n"
            md += f"  - *Рекомендуемое действие:* {l['corrective_action']}\n\n"

        md += """---

### 5. ГРАНИЦЫ ДОКАЗУЕМОСТИ И ГИПОТЕЗЫ (HYPOTHESIS)
*Вопросы, требующие расширения источников или изменения регламента:*

"""
        for h in data["hypotheses"]:
            md += f"- **[{h['id']}] {h['title']}**\n"
            md += f"  - *Статус проверки:* `{h['status']}`\n"
            md += f"  - *Ограничение источника:* {h['boundary_limitation']}\n\n"

        md += """---
*Отчёт сгенерирован автоматически локальным узлом A18.SYSTEMS без внешнего облачного вмешательства.*
"""
        return md


# Пример работы генератора по кейсу депо
if __name__ == "__main__":
    rep = EvidenceReportBuilder(
        pilot_id="PILOT-TCH20-2026-10",
        object_name="Эксплуатационное локомотивное депо (ТЧ-20), ст. Костанай",
        hypothesis_text="Расхождение между табелем прогрева тепловозов и фактическим временем работы дизеля на холостом ходу."
    )

    # Эмуляция фиксации первичных событий через Evidence Core
    ev1 = rep.add_event("telemetry_port_8088", "2026-10-04T03:15:00Z", {"loco_id": "2TE10M-3120", "rpm": 0, "status": "STOP"})
    ev2 = rep.add_event("telemetry_port_8088", "2026-10-04T05:30:00Z", {"loco_id": "2TE10M-3120", "rpm": 750, "status": "IDLE_RUN"})
    ev3 = rep.add_event("manual_sheet_log",    "2026-10-04T07:00:00Z", {"loco_id": "2TE10M-3120", "paper_log_start": "04:00:00Z"})

    # 1. ФАКТЫ
    rep.add_fact("FACT-01", "Фактический пуск дизеля 2ТЭ10М-3120", "Бортовой датчик давления масла / об/мин", ev2["event_hash"][:16], "Запуск зафиксирован в 05:30:00Z. До 05:30 двигатель был заглушен.")
    rep.add_fact("FACT-02", "Запись в бумажном журнале дежурного", "Журнал прогрева депо ТЧ-20", ev3["event_hash"][:16], "В журнал внесена ручная запись о прогреве с 04:00:00Z.")

    # 2. РАСЧЕТЫ
    rep.add_calculation("CALC-01", "Приписанное время работы на холостом ходу", "05:30 - 04:00", 1.5, "часа", ["FACT-01", "FACT-02"])
    rep.add_calculation("CALC-02", "Нормативный перерасход дизельного топлива на приписку", "1.5 ч * 28.5 кг/ч", 42.75, "кг", ["CALC-01"])

    # 3. ЗОНА ПОТЕРИ
    rep.add_loss_zone("LOSS-01", "Необоснованное списание топлива по журналу прогрева", 42.75, "кг ДТ", ["FACT-01", "FACT-02", "CALC-01", "CALC-02"], "Перевести фиксацию прогрева с ручного журнала на автоматическую регистрацию давления масла.")

    # 4. ГИПОТЕЗА И ГРАНИЦА ДОКАЗУЕМОСТИ
    rep.add_hypothesis("HYP-01", "Слив топлива во время технологического отстоя", "UNVERIFIED", "Отсутствуют протоколируемые датчики уровня топлива в баке. Факт списания доказан, факт физического хищения не подтверждён имеющимися источниками.")

    json_f, md_f, r_hash = rep.generate()
    print(f"✅ Evidence Report успешно сгенерирован!")
    print(f"📄 Markdown: {md_f}")
    print(f"📊 JSON:     {json_f}")
    print(f"🔒 SHA-256:  {r_hash}")
