from datetime import datetime, timezone
import json
from pathlib import Path


REPORT_PATH = Path(
    "reports/executive/A18_PILOT_BOARD_v1.0.json"
)


def build_pilot_board():
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "system": "A18.SYSTEMS",
        "layer": "Pilot Board Generator",

        "pilot_board": {
            "type": "EXECUTIVE_ONE_PAGE_VIEW",
            "version": "1.0",
            "purpose": "FIRST_PERSON_MANAGEMENT_VIEW"
        },

        "object": {
            "name": "ENTERPRISE PILOT",
            "stage": "PILOT_VALIDATION"
        },

        "business_question": {
            "question": "Где предприятие теряет управляемость и экономический результат?",
            "approach": "Сначала понять. Потом изменить. Потом автоматизировать."
        },

        "problem_definition": {
            "visibility": "NEEDS_DIAGNOSTIC",
            "process_state": "UNDER_ANALYSIS",
            "economic_effect": "NOT_MEASURED"
        },

        "pilot_scope": {
            "baseline": "A18_BASELINE_DATA_COLLECTOR_v1.0.1",
            "evidence": "A18_PILOT_EVIDENCE_COLLECTOR_v1.0",
            "measurement": "A18_PILOT_MEASUREMENT_ENGINE_v1.0"
        },

        "measurement": {
            "operational_kpi": "ACTIVE",
            "process_kpi": "ACTIVE",
            "economic_kpi": "WAITING_REAL_DATA"
        },

        "risk_view": {
            "operational_risk": "VISIBLE",
            "process_risk": "VISIBLE",
            "financial_risk": "PENDING_REAL_VALUES"
        },

        "value_creation": {
            "effect_chain": [
                "Baseline",
                "Measurement",
                "Delta",
                "ROI",
                "Decision"
            ],
            "current_stage": "ROI_READY"
        },

        "executive_decision": {
            "current_decision": "CONTINUE_REAL_DATA_COLLECTION",
            "future_decision": "SCALE_OR_ADJUST",
            "decision_basis": [
                "Факты",
                "Метрики",
                "Экономический эффект"
            ]
        },

        "status": "A18 PILOT BOARD GENERATOR ONLINE"
    }


def main():
    board = build_pilot_board()

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_PATH.write_text(
        json.dumps(
            board,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    print("\n=== A18 PILOT BOARD GENERATOR v1.0 ===\n")
    print(json.dumps(board, ensure_ascii=False, indent=4))
    print(f"\nREPORT: {REPORT_PATH}")


if __name__ == "__main__":
    main()
