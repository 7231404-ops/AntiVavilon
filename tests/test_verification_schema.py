import unittest
import uuid
from datetime import datetime, timezone

from core.verification.engine import VerificationEngine


def make_valid_evidence():
    return {
        "evidence_id": str(uuid.uuid4()),
        "source": "test",
        "type": "file",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sha256": "a"*64,
        "object_uri": "minio://evidence/test",
        "workflow_id": str(uuid.uuid4()),
        "decision_id": str(uuid.uuid4()),
        "task_id": str(uuid.uuid4()),
        "agent_id": "test_agent",
        "status": "CREATED",
    }


class TestSchemaValidPolicy(unittest.TestCase):

    def test_schema_valid_pass(self):
        ev = make_valid_evidence()
        v = VerificationEngine.verify(ev, policy="schema_valid")
        self.assertEqual(v.result, "PASS")

    def test_schema_valid_fail_missing_field(self):
        ev = make_valid_evidence()
        del ev["sha256"]
        v = VerificationEngine.verify(ev, policy="schema_valid")
        self.assertEqual(v.result, "FAIL")
        self.assertIn("Missing required field", v.reason)

    def test_schema_valid_fail_bad_uuid(self):
        ev = make_valid_evidence()
        ev["evidence_id"] = "not-a-uuid"
        v = VerificationEngine.verify(ev, policy="schema_valid")
        self.assertEqual(v.result, "FAIL")
        self.assertIn("must be UUID", v.reason)


if __name__ == "__main__":
    unittest.main()
