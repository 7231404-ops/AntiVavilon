import unittest
import uuid
from datetime import datetime, timezone

from core.verification.engine import VerificationEngine


def make_evidence(object_uri="minio://evidence/test"):
    return {
        "evidence_id": str(uuid.uuid4()),
        "source": "test",
        "type": "file",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sha256": "a"*64,
        "object_uri": object_uri,
        "workflow_id": str(uuid.uuid4()),
        "decision_id": str(uuid.uuid4()),
        "task_id": str(uuid.uuid4()),
        "agent_id": "test_agent",
        "status": "CREATED",
    }


class TestUriPrefixPolicy(unittest.TestCase):

    def test_uri_prefix_pass(self):
        ev = make_evidence(object_uri="minio://evidence/abc")
        v = VerificationEngine.verify(
            ev,
            policy="object_uri_prefix",
            policy_kwargs={"allowed_prefixes": ["minio://", "s3://"]}
        )
        self.assertEqual(v.result, "PASS")

    def test_uri_prefix_fail(self):
        ev = make_evidence(object_uri="http://example.com/file")
        v = VerificationEngine.verify(
            ev,
            policy="object_uri_prefix",
            policy_kwargs={"allowed_prefixes": ["minio://", "s3://"]}
        )
        self.assertEqual(v.result, "FAIL")
        self.assertIn("not allowed", v.reason)


if __name__ == "__main__":
    unittest.main()
