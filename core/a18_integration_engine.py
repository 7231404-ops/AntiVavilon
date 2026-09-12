#!/usr/bin/env python3

import json
from pathlib import Path

from core.a18_metrics_engine import A18MetricsEngine
from core.a18_decision_engine import A18DecisionEngine
from core.a18_action_planner import A18ActionPlanner
from core.a18_execution_tracker import A18ExecutionTracker
from core.a18_effect_measurement import effect_measurement
from core.a18_enterprise_memory import create_memory_record
from core.a18_learning_engine import analyze_patterns

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

print("\n=== A18 INTEGRATION ENGINE v1.0 ===\n")

metrics_engine = A18MetricsEngine()
metrics = metrics_engine.calculate_metrics()

decision = A18DecisionEngine().analyze(metrics)

plan = A18ActionPlanner().create_plan(decision)

execution = A18ExecutionTracker().track()

effect = effect_measurement()

memory = create_memory_record(
    problem="Недостаточная прозрачность процессов",
    decision=decision["decision"]["action"],
    action="Запуск интегрированного контура",
    expected_effect=effect["economic_validation"]["annual_effect"]
)

learning = analyze_patterns()

report = {
    "system": "A18.SYSTEMS",
    "layer": "Integration Engine",
    "metrics": metrics,
    "decision": decision,
    "plan": plan,
    "execution": execution,
    "effect": effect,
    "memory": memory,
    "learning": learning,
    "status": "A18 EXECUTIVE OS ONLINE"
}

(LOG_DIR / "a18_integration_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=4),
    encoding="utf-8"
)

print("STATUS: A18 EXECUTIVE OS ONLINE")
print("REPORT: logs/a18_integration_report.json")
