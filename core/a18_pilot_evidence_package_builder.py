import os
import json
import shutil
from datetime import datetime, timezone


class A18PilotEvidencePackageBuilder:
    """
    A18 Pilot Evidence Package Builder v1.0

    Формирует доказательный пакет внешнего пилота:
    состояние → измерения → ценность → ROI → решение
    """

    def __init__(self, pilot_id="KTJ_TCHe20"):
        self.pilot_id = pilot_id
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.output_dir = (
            f"reports/pilot_evidence/"
            f"A18_{pilot_id}_EVIDENCE_PACKAGE_v1.0"
        )

    def build(self):
        self.create_structure()
        self.build_executive_summary()
        self.build_registry()
        self.build_roi_model()
        self.build_measurement_state()
        self.build_decision_log()
        self.copy_methodology()
        self.build_readme()

        return self.output_dir

    def create_structure(self):
        os.makedirs(
            f"{self.output_dir}/methodology",
            exist_ok=True
        )

    def write_json(self, filename, data):
        path = f"{self.output_dir}/{filename}"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(
                data,
                f,
                indent=2,
                ensure_ascii=False
            )

    def build_executive_summary(self):
        text = f"""
# A18 Pilot Evidence Package

Pilot:
{self.pilot_id}

Generated:
{self.timestamp}


## Executive Message

Сначала понять.
Потом изменить.
Потом автоматизировать.


## Current State

Baseline:
RECORDED

Evidence:
CONNECTED

Measurement:
ACTIVE

ROI:
READY FOR REAL DATA


## Purpose

Пакет подтверждает полный цикл A18.SYSTEMS:

Диагностика →
Изменение процессов →
Измерение эффекта →
Расчёт ROI →
Управленческое решение
"""

        with open(
            f"{self.output_dir}/executive_summary.md",
            "w",
            encoding="utf-8"
        ) as f:
            f.write(text)

    def build_registry(self):
        data = {
            "pilot_id": self.pilot_id,
            "timestamp": self.timestamp,
            "layers": {
                "baseline": "READY",
                "evidence": "READY",
                "measurement": "READY",
                "value_capture": "READY",
                "delta": "READY",
                "roi": "READY",
                "decision": "READY"
            },
            "status": "WAITING_REAL_DATA"
        }

        self.write_json(
            "evidence_registry.json",
            data
        )

    def build_roi_model(self):
        self.write_json(
            "roi_model.json",
            {
                "status": "READY",
                "formula":
                "ROI = Economic Effect / Investment",
                "real_values_required": True
            }
        )

    def build_measurement_state(self):
        self.write_json(
            "measurement_state.json",
            {
                "sources": [
                    "manual_input",
                    "enterprise_metrics"
                ],
                "state": "READY_FOR_IMPORT"
            }
        )

    def build_decision_log(self):
        self.write_json(
            "decision_log.json",
            [
                {
                    "time": self.timestamp,
                    "event":
                    "EVIDENCE_PACKAGE_CREATED",
                    "system":
                    "A18_CONTROL_CENTER"
                }
            ]
        )

    def copy_methodology(self):
        src = "docs/strategy/A18_POSITIONING_CANON_v1.0.md"

        dst = (
            f"{self.output_dir}/methodology/"
            "A18_POSITIONING_CANON_v1.0.md"
        )

        if os.path.exists(src):
            shutil.copy(src, dst)

    def build_readme(self):
        text = """
# A18 Pilot Evidence Package

Назначение:

Создание доказательной базы для принятия решения о масштабировании.


Содержимое:

- executive_summary.md
- evidence_registry.json
- roi_model.json
- measurement_state.json
- decision_log.json


A18.SYSTEMS
Enterprise Pilot Evidence Layer
"""

        with open(
            f"{self.output_dir}/README.md",
            "w",
            encoding="utf-8"
        ) as f:
            f.write(text)


if __name__ == "__main__":

    print(
        "\n=== A18 PILOT EVIDENCE PACKAGE BUILDER v1.0 ===\n"
    )

    builder = A18PilotEvidencePackageBuilder()

    result = builder.build()

    print(
        json.dumps(
            {
                "status": "READY",
                "package": result
            },
            indent=2,
            ensure_ascii=False
        )
    )
