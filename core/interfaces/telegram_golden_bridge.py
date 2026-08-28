"""Мост между Telegram и Golden Workflow.

Позволяет принимать текстовые сообщения, запускать A18 Golden Workflow
и возвращать структурированный результат для отправки пользователю.
"""

import hashlib
import uuid
from typing import Optional

from core.workflows.golden_workflow import GoldenWorkflow
from core.storage.db import init_db
from core.storage.event_repository import EventRepository
from core.storage.evidence_repository import EvidenceRepository
from core.storage.verification_repository import VerificationRepository
from core.contracts.models import Evidence, Verification
from core.events.event import Event


def save_result(result):
    """Сохраняет результат workflow в БД."""
    init_db()

    evidence_dict = result["evidence"]
    EvidenceRepository.save(Evidence(
        evidence_id=evidence_dict["evidence_id"],
        source=evidence_dict["source"],
        type=evidence_dict["type"],
        created_at=evidence_dict["created_at"],
        sha256=evidence_dict["sha256"],
        object_uri=evidence_dict["object_uri"],
        workflow_id=evidence_dict["workflow_id"],
        decision_id=evidence_dict["decision_id"],
        task_id=evidence_dict["task_id"],
        agent_id=evidence_dict["agent_id"],
        status=evidence_dict["status"],
    ))

    verification_dict = result["verification"]
    VerificationRepository.save(Verification(
        verification_id=verification_dict["verification_id"],
        evidence_id=verification_dict["evidence_id"],
        policy=verification_dict["policy"],
        checked_at=verification_dict["checked_at"],
        verifier=verification_dict["verifier"],
        result=verification_dict["result"],
        reason=verification_dict["reason"],
    ))

    for ev in result["events"]:
        EventRepository.save(Event(
            event_id=ev["event_id"],
            event_type=ev["event_type"],
            event_version=ev["event_version"],
            occurred_at=ev["occurred_at"],
            producer=ev["producer"],
            correlation_id=ev["correlation_id"],
            causation_id=ev["causation_id"],
            payload=ev["payload"],
        ))


class TelegramGoldenBridge:
    """Обрабатывает входящие текстовые сообщения через Golden Workflow."""

    def __init__(
        self,
        verification_policy: str = "checksum_match",
        verification_kwargs_override: Optional[dict] = None,
    ):
        self.verification_policy = verification_policy
        self.verification_kwargs_override = verification_kwargs_override

    def handle_message(self, text: str, source: str = "telegram") -> dict:
        """
        Запускает Golden Workflow для сообщения.

        :param text: текст входящего сообщения
        :param source: источник (по умолчанию telegram)
        :return: словарь с comm_id, task_closed, verification_result, message
        """
        comm_payload = {
            "comm_id": str(uuid.uuid4()),
            "source": source,
            "text": text,
        }

        # Определяем аргументы верификации
        if self.verification_kwargs_override is not None:
            verification_kwargs = self.verification_kwargs_override
        elif self.verification_policy == "checksum_match":
            expected_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
            verification_kwargs = {"expected_sha256": expected_sha}
        else:
            # Для политик, требующих явных параметров, но не переданных,
            # оставляем пустой словарь, что приведёт к FAIL при выполнении.
            verification_kwargs = {}

        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=comm_payload,
            verification_policy=self.verification_policy,
            verification_kwargs=verification_kwargs,
        )

        save_result(result)

        if result["task_closed"]:
            reply = "✅ Задача выполнена и верифицирована (PASS)."
        else:
            reply = "❌ Задача не выполнена: верификация не пройдена (FAIL)."

        return {
            "comm_id": comm_payload["comm_id"],
            "task_closed": result["task_closed"],
            "verification_result": result["verification"]["result"],
            "verification_reason": result["verification"]["reason"],
            "reply": reply,
        }
