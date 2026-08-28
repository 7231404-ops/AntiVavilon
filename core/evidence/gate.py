"""A18 Evidence Gate: валидация и проверка готовности Evidence к верификации."""

from typing import Union
from core.contracts.models import Evidence
from core.contracts.validators import validate_evidence, validate_sha256


class EvidenceGate:
    """Контрольная точка: без корректного Evidence не может быть Verification."""

    @staticmethod
    def validate(evidence: Union[Evidence, dict]) -> None:
        """
        Проверяет Evidence по контракту.
        Выбрасывает ValueError при несоответствии.
        """
        if isinstance(evidence, Evidence):
            data = evidence.to_dict()
        elif isinstance(evidence, dict):
            data = evidence
        else:
            raise TypeError("Evidence must be instance of Evidence or dict")

        errors = validate_evidence(data)
        if errors:
            raise ValueError(f"Invalid Evidence: {errors}")

        # Дополнительная проверка sha256 (формат)
        if not validate_sha256(data['sha256']):
            raise ValueError("sha256 format invalid")

        # Статус должен быть CREATED (REJECTED не допускается к верификации)
        if data['status'] != 'CREATED':
            raise ValueError("Evidence status must be CREATED for verification")

        # Проверяем связи с workflow, decision, task, agent
        for field in ['workflow_id', 'decision_id', 'task_id', 'agent_id']:
            if not data.get(field):
                raise ValueError(f"Missing linkage field: {field}")

    @staticmethod
    def is_ready_for_verification(evidence: Union[Evidence, dict]) -> bool:
        """Возвращает True, если Evidence проходит gate."""
        try:
            EvidenceGate.validate(evidence)
            return True
        except (ValueError, TypeError):
            return False
