import unittest
import uuid
from datetime import datetime, timezone

from core.verification.engine import VerificationEngine


def make_evidence(size_bytes=None, mime_type=None):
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
        "size_bytes": size_bytes,
        "mime_type": mime_type,
    }


class TestSizeMimePolicies(unittest.TestCase):

    def test_file_size_limit_pass(self):
        ev = make_evidence(size_bytes=1024)
        v = VerificationEngine.verify(ev, policy="file_size_limit", policy_kwargs={"max_bytes": 2048})
        self.assertEqual(v.result, "PASS")

    def test_file_size_limit_fail(self):
        ev = make_evidence(size_bytes=4096)
        v = VerificationEngine.verify(ev, policy="file_size_limit", policy_kwargs={"max_bytes": 2048})
        self.assertEqual(v.result, "FAIL")
        self.assertIn("exceeds limit", v.reason)

    def test_file_size_limit_missing_size(self):
        ev = make_evidence(size_bytes=None)
        v = VerificationEngine.verify(ev, policy="file_size_limit", policy_kwargs={"max_bytes": 2048})
        self.assertEqual(v.result, "FAIL")
        self.assertIn("size_bytes not provided", v.reason)

    def test_mime_type_pass(self):
        ev = make_evidence(mime_type="image/png")
        v = VerificationEngine.verify(ev, policy="mime_type", policy_kwargs={"allowed_mime_types": ["image/png", "image/jpeg"]})
        self.assertEqual(v.result, "PASS")

    def test_mime_type_fail(self):
        ev = make_evidence(mime_type="application/pdf")
        v = VerificationEngine.verify(ev, policy="mime_type", policy_kwargs={"allowed_mime_types": ["image/png", "image/jpeg"]})
        self.assertEqual(v.result, "FAIL")
        self.assertIn("not in allowlist", v.reason)


if __name__ == "__main__":
    unittest.main()
