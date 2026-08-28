import unittest
import hashlib
import uuid
import sqlite3

from core.workflows.golden_workflow import GoldenWorkflow
from core.storage.db import init_db
from core.storage.event_repository import EventRepository
from core.storage.evidence_repository import EvidenceRepository
from core.storage.verification_repository import VerificationRepository
from core.contracts.models import Evidence, Verification
from core.events.event import Event


class TestBusinessIdempotency(unittest.TestCase):

    def setUp(self):
        init_db()

    def _save_result(self, result):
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

        verification_dict = result["verification"]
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

    def _count_all(self):
        conn = sqlite3.connect("data/a18_foundation.db")
        cur = conn.cursor()
        counts = {}
        for table in ["events", "evidence", "verification"]:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cur.fetchone()[0]
        conn.close()
        return counts

    def test_two_runs_same_comm_produce_no_extra_rows(self):
        comm_payload = {
            "comm_id": str(uuid.uuid4()),
            "source": "test",
            "text": "Business idempotency"
        }
        expected_sha = hashlib.sha256(b"Business idempotency").hexdigest()

        # Первый запуск
        wf1 = GoldenWorkflow()
        result1 = wf1.run(
            comm_payload=comm_payload,
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": expected_sha}
        )
        self._save_result(result1)
        counts_after_first = self._count_all()

        # Второй запуск с тем же comm_payload
        wf2 = GoldenWorkflow()
        result2 = wf2.run(
            comm_payload=comm_payload,
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": expected_sha}
        )
        self._save_result(result2)
        counts_after_second = self._count_all()

        # Проверяем, что количество строк не увеличилось
        self.assertEqual(counts_after_first["events"], counts_after_second["events"])
        self.assertEqual(counts_after_first["evidence"], counts_after_second["evidence"])
        self.assertEqual(counts_after_first["verification"], counts_after_second["verification"])


if __name__ == "__main__":
    unittest.main()
