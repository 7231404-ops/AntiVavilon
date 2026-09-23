"""
Контракт Evidence Gate для AntiVavilon Loss Control.
Принцип: Нет доказательства — нет закрытого риска.
Никаких обвинений: статус 'Регламентная реакция не подтверждена'.
"""

from dataclasses import dataclass, field
from typing import Optional, List
import datetime

@dataclass
class FactLayer:
    hours: float
    description: str
    source_docs: List[str]  # e.g., ["Табель ТУ-1", "Журнал ТУ-152"]
    verified: bool = False

@dataclass
class CalculationLayer:
    base_rate_kzt: float
    hours: float
    multiplier: float
    total_fot_loss_kzt: float
    status: str = "CALCULATED"

@dataclass
class LossZoneLayer:
    signal_lead_time_hours: float
    deviation_metric: str
    reaction_status: str = "РЕГЛАМЕНТНАЯ РЕАКЦИЯ НЕ ПОДТВЕРЖДЕНА"
    status: str = "NEEDS EVIDENCE"

@dataclass
class HypothesisLayer:
    preventable_damage_estimate_kzt: float
    basis: str
    status: str = "HYPOTHESIS"

@dataclass
class LossEvent:
    event_id: str
    unit_id: str
    fact: FactLayer
    calculation: CalculationLayer
    loss_zone: LossZoneLayer
    hypothesis: HypothesisLayer
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().isoformat())

    def to_dict(self):
        return {
            "event_id": self.event_id,
            "unit_id": self.unit_id,
            "fact": {
                "hours": self.fact.hours,
                "description": self.fact.description,
                "sources": self.fact.source_docs,
                "status": "VERIFIED" if self.fact.verified else "UNVERIFIED"
            },
            "calculation": {
                "fot_loss_kzt": self.calculation.total_fot_loss_kzt,
                "formula": f"{self.calculation.hours} ч × {self.calculation.base_rate_kzt} ₸ × {self.calculation.multiplier}",
                "status": self.calculation.status
            },
            "loss_zone": {
                "lead_time": f"{self.loss_zone.signal_lead_time_hours} ч до отказа",
                "metric": self.loss_zone.deviation_metric,
                "reaction": self.loss_zone.reaction_status,
                "status": self.loss_zone.status
            },
            "hypothesis": {
                "preventable_kzt": self.hypothesis.preventable_damage_estimate_kzt,
                "basis": self.hypothesis.basis,
                "status": self.hypothesis.status
            }
        }
