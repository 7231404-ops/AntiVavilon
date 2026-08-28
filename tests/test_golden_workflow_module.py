import unittest
import hashlib
import uuid

from core.workflows.golden_workflow import GoldenWorkflow


class TestGoldenWorkflowModule(unittest.TestCase):

    def _valid_comm_payload(self):
        return {
            "comm_id": str(uuid.uuid4()),
            "source": "test",
            "text": "Hello A18"
        }

    def test_success_scenario(self):
        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=self._valid_comm_payload(),
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": hashlib.sha256(b"Hello A18").hexdigest()}
        )
        self.assertTrue(result["task_closed"])
        # Должны быть события: COMM, DECISION, TASK_CREATED, TASK_STARTED,
        # EVIDENCE_CREATED, VERIFICATION_REQUESTED, VERIFICATION_PASSED, TASK_COMPLETED
        event_types = [e["event_type"] for e in result["events"]]
        self.assertIn("COMM.RECEIVED", event_types)
        self.assertIn("DECISION.CREATED", event_types)
        self.assertIn("TASK.CREATED", event_types)
        self.assertIn("TASK.STARTED", event_types)
        self.assertIn("EVIDENCE.CREATED", event_types)
        self.assertIn("VERIFICATION.REQUESTED", event_types)
        self.assertIn("VERIFICATION.PASSED", event_types)
        self.assertIn("TASK.COMPLETED", event_types)
        self.assertNotIn("VERIFICATION.FAILED", event_types)
        # Проверяем причинно-следственную связь: correlation_id одинаковый
        correlations = {e["correlation_id"] for e in result["events"]}
        self.assertEqual(len(correlations), 1)

    def test_failure_scenario_checksum(self):
        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=self._valid_comm_payload(),
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": hashlib.sha256(b"Wrong data").hexdigest()}
        )
        self.assertFalse(result["task_closed"])
        event_types = [e["event_type"] for e in result["events"]]
        self.assertIn("VERIFICATION.FAILED", event_types)
        self.assertNotIn("TASK.COMPLETED", event_types)
        # Проверяем, что причина FAIL ведёт к отсутствию COMPLETED
        self.assertNotIn("TASK.COMPLETED", event_types)

    def test_failure_scenario_future_timestamp(self):
        from datetime import datetime, timezone, timedelta
        future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=self._valid_comm_payload(),
            evidence_created_at=future,
            verification_policy="timestamp_valid"
        )
        self.assertFalse(result["task_closed"])
        event_types = [e["event_type"] for e in result["events"]]
        self.assertIn("VERIFICATION.FAILED", event_types)
        self.assertNotIn("TASK.COMPLETED", event_types)


if __name__ == "__main__":
    unittest.main()
