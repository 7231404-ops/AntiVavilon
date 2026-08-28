import unittest
import uuid
from datetime import datetime, timezone

from core.contracts.models import Evidence
from core.verification.engine import VerificationEngine


def make_evidence(source="test_source", type_="test_type", sha256="a"*64):
    return {
        "evidence_id": str(uuid.uuid4()),
        "source": source,
        "type": type_,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sha256": sha256,
        "object_uri": "minio://bucket/evidence",
        "workflow_id": str(uuid.uuid4()),
        "decision_id": str(uuid.uuid4()),
        "task_id": str(uuid.uuid4()),
        "agent_id": "test_agent",
        "status": "CREATED",
    }


class TestVerificationPolicies(unittest.TestCase):

    def test_source_allowlist_pass(self):
        ev = make_evidence(source="telegram")
        v = VerificationEngine.verify(ev, policy="source_allowlist", policy_kwargs={"allowed_sources": ["telegram", "email"]})
        self.assertEqual(v.result, "PASS")

    def test_source_allowlist_fail(self):
        ev = make_evidence(source="unknown")
        v = VerificationEngine.verify(ev, policy="source_allowlist", policy_kwargs={"allowed_sources": ["telegram", "email"]})
        self.assertEqual(v.result, "FAIL")
        self.assertIn("not in allowlist", v.reason)

    def test_type_allowlist_pass(self):
        ev = make_evidence(type_="screenshot")
        v = VerificationEngine.verify(ev, policy="type_allowlist", policy_kwargs={"allowed_types": ["screenshot", "log"]})
        self.assertEqual(v.result, "PASS")

    def test_type_allowlist_fail(self):
        ev = make_evidence(type_="video")
        v = VerificationEngine.verify(ev, policy="type_allowlist", policy_kwargs={"allowed_types": ["screenshot", "log"]})
        self.assertEqual(v.result, "FAIL")
        self.assertIn("not in allowlist", v.reason)


if __name__ == "__main__":
    unittest.main()
