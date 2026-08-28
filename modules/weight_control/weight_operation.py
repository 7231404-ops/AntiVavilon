from core.decision_evidence import Decision, Evidence, DecisionStatus
from datetime import datetime, timezone

class WeightOperation:
    """
    Доменная модель операции взвешивания.
    Использует Decision из A18 CORE для управления доказательным циклом.
    """
    def __init__(self, id: str, vehicle_id: str, operator_id: str):
        self.id = id
        self.vehicle_id = vehicle_id
        self.operator_id = operator_id
        self.gross_weight = None
        self.tare_weight = None
        self.gross_timestamp = None
        self.tare_timestamp = None
        claim = f"Взвешивание {vehicle_id}"
        self.decision = Decision(id=id, claim=claim, owner=operator_id)

    @property
    def status(self):
        return self.decision.status

    def record_gross(self, weight: float, timestamp: str):
        """Зафиксировать брутто (до разгрузки). Не создаёт Evidence немедленно."""
        if self.gross_weight is not None:
            raise RuntimeError("Gross weight already recorded")
        self.gross_weight = weight
        self.gross_timestamp = timestamp

    def record_tare(self, weight: float, timestamp: str):
        """Зафиксировать тару (после разгрузки). Не создаёт Evidence немедленно."""
        if self.tare_weight is not None:
            raise RuntimeError("Tare weight already recorded")
        self.tare_weight = weight
        self.tare_timestamp = timestamp

    def _build_payload(self) -> dict:
        if self.gross_weight is None or self.tare_weight is None:
            raise RuntimeError("Both gross and tare weights must be recorded before building evidence")
        return {
            "vehicle_id": self.vehicle_id,
            "operator_id": self.operator_id,
            "gross_weight": self.gross_weight,
            "tare_weight": self.tare_weight,
            "gross_timestamp": self.gross_timestamp,
            "tare_timestamp": self.tare_timestamp,
            "net_weight": self.gross_weight - self.tare_weight
        }

    def build_evidence(self) -> Evidence:
        """Создаёт единый Evidence с хэшем всех данных взвешивания."""
        payload = self._build_payload()
        ev_id = f"{self.id}-evidence"
        source = "weight_control"
        timestamp = datetime.now(timezone.utc).isoformat()
        sha = Evidence.compute_hash(payload)
        return Evidence(id=ev_id, source=source, timestamp=timestamp, payload=payload, sha256=sha)

    def attach_evidence(self):
        """Прикрепляет Evidence к Decision и переводит статус в EVIDENCE_ATTACHED."""
        ev = self.build_evidence()
        self.decision.attach_evidence(ev)

    def decide(self, decision_text: str):
        self.decision.decide(decision_text)

    def act(self, action_text: str):
        self.decision.act(action_text)

    def record_result(self, result: dict = None):
        if result is None:
            result = {"net_weight": self.gross_weight - self.tare_weight}
        self.decision.record_result(result)

    def verify(self, verification_payload: dict):
        self.decision.verify(verification_payload)

    def reproduce(self, reproduction_payload: dict):
        self.decision.reproduce(reproduction_payload)

    def confirm(self):
        self.decision.confirm()
