import unittest
import hashlib
import uuid
from datetime import datetime, timezone, timedelta

from core.contracts.models import Evidence
from core.events.event import Event, EventType
from core.evidence.gate import EvidenceGate
from core.verification.engine import VerificationEngine


class TestGoldenWorkflow(unittest.TestCase):

    def _make_evidence(self, expected_sha256=None, created_at=None):
        evidence_id = str(uuid.uuid4())
        workflow_id = str(uuid.uuid4())
        decision_id = str(uuid.uuid4())
        task_id = str(uuid.uuid4())
        agent_id = str(uuid.uuid4())
        source = "test_source"
        type_ = "test_type"
        object_uri = "minio://bucket/evidence"
        if expected_sha256 is None:
            sha256 = hashlib.sha256(b"test_data").hexdigest()
        else:
            sha256 = expected_sha256
        if created_at is None:
            created_at = datetime.now(timezone.utc).isoformat()
        return Evidence(
            evidence_id=evidence_id,
            source=source,
            type=type_,
            created_at=created_at,
            sha256=sha256,
            object_uri=object_uri,
            workflow_id=workflow_id,
            decision_id=decision_id,
            task_id=task_id,
            agent_id=agent_id,
            status="CREATED"
        )

    def _create_chain(self):
        comm_event = Event.new(EventType.COMM_RECEIVED, producer="test")
        decision_event = Event.new(
            EventType.DECISION_CREATED,
            producer="test",
            correlation_id=comm_event.correlation_id,
            causation_id=comm_event.event_id
        )
        task_event = Event.new(
            EventType.TASK_CREATED,
            producer="test",
            correlation_id=decision_event.correlation_id,
            causation_id=decision_event.event_id
        )
        return comm_event, decision_event, task_event

    def test_success_workflow(self):
        # 1. События
        comm, decision, task_created = self._create_chain()
        # 2. Создаём Evidence
        evidence = self._make_evidence()
        # 3. EvidenceGate
        self.assertTrue(EvidenceGate.is_ready_for_verification(evidence))
        # 4. VerificationEngine с совпадающим хешем и временем
        verification = VerificationEngine.verify(
            evidence.to_dict(),
            policy='checksum_match',
            policy_kwargs={'expected_sha256': evidence.sha256}
        )
        self.assertEqual(verification.result, "PASS")
        v2 = VerificationEngine.verify(
            evidence.to_dict(),
            policy='timestamp_valid'
        )
        self.assertEqual(v2.result, "PASS")
        # 5. Создаём событие TASK.COMPLETED
        completed_event = Event.new(
            EventType.TASK_COMPLETED,
            producer="test",
            correlation_id=task_created.correlation_id,
            causation_id=task_created.event_id,
            payload={"task_id": evidence.task_id}
        )
        self.assertEqual(completed_event.event_type, EventType.TASK_COMPLETED)

    def test_failure_workflow_checksum(self):
        # 1. События
        comm, decision, task_created = self._create_chain()
        # 2. Evidence с правильным хешем
        evidence = self._make_evidence()
        self.assertTrue(EvidenceGate.is_ready_for_verification(evidence))
        # 3. Verification с неправильным expected_sha256 -> FAIL
        wrong_sha = hashlib.sha256(b"wrong").hexdigest()
        verification = VerificationEngine.verify(
            evidence.to_dict(),
            policy='checksum_match',
            policy_kwargs={'expected_sha256': wrong_sha}
        )
        self.assertEqual(verification.result, "FAIL")
        # 4. TASK не завершён, поэтому TASK.COMPLETED не создаём
        # Здесь просто проверяем, что FAIL не позволяет завершить задачу
        self.assertEqual(verification.result, "FAIL")

    def test_failure_workflow_future_timestamp(self):
        evidence = self._make_evidence(created_at=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
        self.assertTrue(EvidenceGate.is_ready_for_verification(evidence))
        verification = VerificationEngine.verify(
            evidence.to_dict(),
            policy='timestamp_valid'
        )
        self.assertEqual(verification.result, "FAIL")


if __name__ == '__main__':
    unittest.main()
