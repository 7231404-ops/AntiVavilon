"""A18 Golden Workflow: COMM → DECISION → TASK → EVIDENCE → VERIFICATION."""

from typing import Optional
import uuid
import hashlib
from datetime import datetime, timezone

from core.contracts.models import Evidence
from core.events.event import Event, EventType
from core.evidence.gate import EvidenceGate
from core.verification.engine import VerificationEngine
from core.observability.logger import log_event
from core.observability.notifier import notify_workflow_result


class GoldenWorkflow:
    """Канонический сценарий A18 с Evidence Gate, идемпотентностью и логированием."""

    NAMESPACE_DNS = uuid.NAMESPACE_DNS

    def __init__(self, producer: str = "a18_golden_workflow"):
        self.producer = producer
        self.events: list[Event] = []

    @staticmethod
    def _deterministic_uuid(seed: str) -> str:
        """Генерирует стабильный UUID v5 на основе seed."""
        return str(uuid.uuid5(GoldenWorkflow.NAMESPACE_DNS, seed))

    def _push_and_log(self, event: Event) -> Event:
        """Добавляет событие в список и пишет в лог."""
        self.events.append(event)
        log_event(
            event_type=event.event_type,
            payload=event.payload,
            correlation_id=event.correlation_id,
            causation_id=event.causation_id,
        )
        return event

    def run(
        self,
        comm_payload: dict,
        evidence_sha256: Optional[str] = None,
        evidence_created_at: Optional[str] = None,
        verification_policy: str = "checksum_match",
        verification_kwargs: Optional[dict] = None,
        business_key: Optional[str] = None,
    ) -> dict:
        """
        Выполняет полный цикл Golden Workflow.

        :param comm_payload: данные коммуникации (comm_id, source, text)
        :param evidence_sha256: SHA-256 для Evidence; если None, генерируется из comm_payload.text
        :param evidence_created_at: ISO-8601 время создания Evidence; по умолчанию now UTC
        :param verification_policy: имя политики для проверки
        :param verification_kwargs: аргументы политики (например, expected_sha256)
        :param business_key: бизнес-ключ для идемпотентности; по умолчанию comm_payload['comm_id']
        :return: словарь с результатами
        """
        if business_key is None:
            business_key = comm_payload.get("comm_id")
            if not business_key:
                raise ValueError("business_key or comm_payload['comm_id'] must be provided")

        def uid(suffix: str) -> str:
            return self._deterministic_uuid(f"{business_key}:{suffix}")

        # 1. COMM.RECEIVED
        comm_event = self._push_and_log(Event.new(
            EventType.COMM_RECEIVED,
            producer=self.producer,
            event_id=uid("comm_event"),
            correlation_id=uid("correlation"),
            causation_id=uid("comm_event"),
            payload=comm_payload,
        ))

        # 2. DECISION.CREATED
        decision_id = uid("decision")
        decision_event = self._push_and_log(Event.new(
            EventType.DECISION_CREATED,
            producer=self.producer,
            event_id=uid("decision_event"),
            correlation_id=comm_event.correlation_id,
            causation_id=comm_event.event_id,
            payload={
                "decision_id": decision_id,
                "comm_id": comm_payload.get("comm_id", comm_event.event_id),
                "rationale": "Auto decision based on comm",
            },
        ))

        # 3. TASK.CREATED
        task_id = uid("task")
        task_created_event = self._push_and_log(Event.new(
            EventType.TASK_CREATED,
            producer=self.producer,
            event_id=uid("task_created_event"),
            correlation_id=decision_event.correlation_id,
            causation_id=decision_event.event_id,
            payload={
                "task_id": task_id,
                "decision_id": decision_id,
                "description": f"Execute task for comm {comm_payload.get('comm_id')}",
            },
        ))

        # 4. TASK.STARTED
        self._push_and_log(Event.new(
            EventType.TASK_STARTED,
            producer=self.producer,
            event_id=uid("task_started_event"),
            correlation_id=task_created_event.correlation_id,
            causation_id=task_created_event.event_id,
            payload={"task_id": task_id},
        ))

        # 5. EVIDENCE.CREATED
        if evidence_sha256 is None:
            evidence_sha256 = hashlib.sha256(comm_payload.get("text", "").encode("utf-8")).hexdigest()
        if evidence_created_at is None:
            evidence_created_at = datetime.now(timezone.utc).isoformat()

        evidence_id = uid("evidence")
        evidence = Evidence(
            evidence_id=evidence_id,
            source=comm_payload.get("source", "unknown"),
            type="workflow_evidence",
            created_at=evidence_created_at,
            sha256=evidence_sha256,
            object_uri=f"minio://evidence/{evidence_id}",
            workflow_id=task_created_event.correlation_id,
            decision_id=decision_id,
            task_id=task_id,
            agent_id=self.producer,
            status="CREATED"
        )

        evidence_event = self._push_and_log(Event.new(
            EventType.EVIDENCE_CREATED,
            producer=self.producer,
            event_id=uid("evidence_event"),
            correlation_id=task_created_event.correlation_id,
            causation_id=task_created_event.event_id,
            payload={"evidence_id": evidence.evidence_id, "task_id": task_id},
        ))

        # 6. Проверка Evidence через Gate
        EvidenceGate.validate(evidence)

        # 7. Verification
        verification = VerificationEngine.verify(
            evidence.to_dict(),
            policy=verification_policy,
            verifier=self.producer,
            policy_kwargs=verification_kwargs or {},
        )
        verification.verification_id = uid("verification")

        # 8. VERIFICATION.REQUESTED
        verification_request_event = self._push_and_log(Event.new(
            EventType.VERIFICATION_REQUESTED,
            producer=self.producer,
            event_id=uid("verification_requested_event"),
            correlation_id=evidence_event.correlation_id,
            causation_id=evidence_event.event_id,
            payload={
                "verification_id": verification.verification_id,
                "evidence_id": evidence.evidence_id,
                "policy": verification_policy,
            },
        ))

        # 9. VERIFICATION.PASSED / FAILED
        if verification.result == "PASS":
            verification_result_event = self._push_and_log(Event.new(
                EventType.VERIFICATION_PASSED,
                producer=self.producer,
                event_id=uid("verification_passed_event"),
                correlation_id=verification_request_event.correlation_id,
                causation_id=verification_request_event.event_id,
                payload={
                    "verification_id": verification.verification_id,
                    "evidence_id": evidence.evidence_id,
                },
            ))

            # 10. TASK.COMPLETED
            self._push_and_log(Event.new(
                EventType.TASK_COMPLETED,
                producer=self.producer,
                event_id=uid("task_completed_event"),
                correlation_id=task_created_event.correlation_id,
                causation_id=verification_result_event.event_id,
                payload={"task_id": task_id},
            ))
            task_closed = True
        else:
            self._push_and_log(Event.new(
                EventType.VERIFICATION_FAILED,
                producer=self.producer,
                event_id=uid("verification_failed_event"),
                correlation_id=verification_request_event.correlation_id,
                causation_id=verification_request_event.event_id,
                payload={
                    "verification_id": verification.verification_id,
                    "evidence_id": evidence.evidence_id,
                    "reason": verification.reason,
                },
            ))
            task_closed = False

        # Webhook-уведомление о результате
        notify_workflow_result({
            "comm_id": comm_payload.get("comm_id", ""),
            "task_closed": task_closed,
            "verification_result": verification.result,
            "verification_reason": verification.reason,
        })

        return {
            "events": [e.to_dict() for e in self.events],
            "evidence": evidence.to_dict(),
            "verification": verification.to_dict(),
            "task_closed": task_closed,
        }
