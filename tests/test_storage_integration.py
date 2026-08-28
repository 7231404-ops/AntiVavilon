import unittest
import hashlib
import uuid

from core.workflows.golden_workflow import GoldenWorkflow
from core.storage.db import init_db
from core.storage.evidence_repository import EvidenceRepository
from core.storage.verification_repository import VerificationRepository
from core.storage.event_repository import EventRepository
from core.contracts.models import Evidence


class TestStorageIntegration(unittest.TestCase):

    def setUp(self):
        init_db()

    def test_full_cycle_persists_to_sqlite(self):
        # 1. Готовим comm payload
        comm_payload = {
            "comm_id": str(uuid.uuid4()),
            "source": "test",
            "text": "Persist me"
        }
        expected_sha = hashlib.sha256(b"Persist me").hexdigest()

        # 2. Запускаем Golden Workflow
        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=comm_payload,
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": expected_sha}
        )
        self.assertTrue(result["task_closed"])

        # 3. Сохраняем Evidence
        evidence_dict = result["evidence"]
        evidence = Evidence(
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
        )
        EvidenceRepository.save(evidence)

        # 4. Сохраняем Verification
        verification_dict = result["verification"]
        from core.contracts.models import Verification
        verification = Verification(
            verification_id=verification_dict["verification_id"],
            evidence_id=verification_dict["evidence_id"],
            policy=verification_dict["policy"],
            checked_at=verification_dict["checked_at"],
            verifier=verification_dict["verifier"],
            result=verification_dict["result"],
            reason=verification_dict["reason"],
        )
        VerificationRepository.save(verification)

        # 5. Сохраняем Events
        from core.events.event import Event
        for ev in result["events"]:
            event = Event(
                event_id=ev["event_id"],
                event_type=ev["event_type"],
                event_version=ev["event_version"],
                occurred_at=ev["occurred_at"],
                producer=ev["producer"],
                correlation_id=ev["correlation_id"],
                causation_id=ev["causation_id"],
                payload=ev["payload"],
            )
            EventRepository.save(event)

        # 6. Проверяем загрузку обратно
        loaded_evidence = EvidenceRepository.get_by_id(evidence.evidence_id)
        self.assertIsNotNone(loaded_evidence)
        self.assertEqual(loaded_evidence.sha256, expected_sha)
        self.assertEqual(loaded_evidence.status, "CREATED")

        loaded_verification = VerificationRepository.get_by_evidence_id(evidence.evidence_id)
        self.assertEqual(len(loaded_verification), 1)
        self.assertEqual(loaded_verification[0].result, "PASS")

        loaded_events = EventRepository.get_by_correlation_id(wf.events[0].correlation_id)
        self.assertEqual(len(loaded_events), len(result["events"]))
        self.assertIn("TASK.COMPLETED", [e.event_type for e in loaded_events])


if __name__ == "__main__":
    unittest.main()
