import unittest
import uuid
import hashlib
import json
from pathlib import Path

from core.workflows.golden_workflow import GoldenWorkflow
from core.observability.logger import LOG_PATH


class TestLogging(unittest.TestCase):

    def test_workflow_logs_events(self):
        # Запоминаем текущий размер лога
        if LOG_PATH.exists():
            before = LOG_PATH.stat().st_size
        else:
            before = 0

        comm = {
            "comm_id": str(uuid.uuid4()),
            "source": "test_log",
            "text": "logging test"
        }
        expected_sha = hashlib.sha256(b"logging test").hexdigest()
        wf = GoldenWorkflow()
        wf.run(comm, verification_policy="checksum_match", verification_kwargs={"expected_sha256": expected_sha})

        self.assertTrue(LOG_PATH.exists())
        after = LOG_PATH.stat().st_size
        self.assertGreater(after, before, "Log file size should increase after workflow run")

        with open(LOG_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
        self.assertTrue(len(lines) >= 8)
        last = json.loads(lines[-1])
        self.assertIn(last["event_type"], ["TASK.COMPLETED", "VERIFICATION.FAILED"])


if __name__ == "__main__":
    unittest.main()
