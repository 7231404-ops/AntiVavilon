from datetime import datetime, timezone
import json
from pathlib import Path


REPORT_PATH = Path(
    "reports/customer/A18_CUSTOMER_VALUE_CASE_v1.0.json"
)


def build_value_case():
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "system": "A18.SYSTEMS",
        "layer": "Customer Value Case Generator",

        "document": {
            "type": "CUSTOMER_VALUE_CASE",
            "version": "1.0",
            "purpose": "ENTERPRISE_VALUE_PROOF"
        },

        "customer_view": {
            "focus": "ECONOMIC_RESULT",
            "language": "EXECUTIVE_MANAGEMENT",
            "principle": "Не продаём технологии. Показываем управляемый результат."
        },

        "before_state": {
            "visibility": "LIMITED",
            "process_control": "PARTIAL",
            "economic_measurement": "ABSENT_OR_FRAGMENTED"
        },

        "a18_intervention": {
            "stage_1": "Диагностика реального состояния",
            "stage_2": "Выявление потерь и рисков",
            "stage_3": "Изменение процессов",
            "stage_4": "Автоматизация подтверждённых решений"
        },

        "measurement_framework": {
            "baseline": "RECORDED",
            "evidence": "CONNECTED",
            "kpi_tracking": "ACTIVE",
            "effect_calculation": "READY"
        },

        "value_dimensions": {
            "operational": "WAITING_REAL_RESULTS",
            "process": "WAITING_REAL_RESULTS",
            "economic": "WAITING_REAL_RESULTS",
            "financial": "WAITING_REAL_RESULTS"
        },

        "roi_logic": {
            "status": "READY",
            "formula": "ROI = Economic Effect / Investment",
            "real_values_required": True
        },

        "executive_decision": {
            "current_stage": "PILOT_VALIDATION",
            "next_decision": "SCALE_OR_ADJUST",
            "decision_basis": [
                "Факты",
                "Измерения",
                "Экономический эффект"
            ]
        },

        "positioning": {
            "message": "Сначала понять. Потом изменить. Потом автоматизировать.",
            "category": "Методология управляемых изменений предприятия"
        },

        "status": "A18 CUSTOMER VALUE CASE GENERATOR ONLINE"
    }


def main():
    report = build_value_case()

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_PATH.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    print("\n=== A18 CUSTOMER VALUE CASE GENERATOR v1.0 ===\n")
    print(json.dumps(report, ensure_ascii=False, indent=4))
    print(f"\nREPORT: {REPORT_PATH}")


if __name__ == "__main__":
    main()
