#!/usr/bin/env python
"""CLI для запуска Golden Workflow с сохранением в SQLite."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import hashlib
import uuid

from core.workflows.golden_workflow import GoldenWorkflow
from core.storage.db import init_db
from core.storage.event_repository import EventRepository
from core.storage.evidence_repository import EvidenceRepository
from core.storage.verification_repository import VerificationRepository
from core.contracts.models import Evidence, Verification
from core.events.event import Event


def save_result(result):
    """Сохраняет результат workflow в БД."""
    init_db()

    evidence_dict = result["evidence"]
    EvidenceRepository.save(Evidence(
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
    ))

    verification_dict = result["verification"]
    VerificationRepository.save(Verification(
        verification_id=verification_dict["verification_id"],
        evidence_id=verification_dict["evidence_id"],
        policy=verification_dict["policy"],
        checked_at=verification_dict["checked_at"],
        verifier=verification_dict["verifier"],
        result=verification_dict["result"],
        reason=verification_dict["reason"],
    ))

    for ev in result["events"]:
        EventRepository.save(Event(
            event_id=ev["event_id"],
            event_type=ev["event_type"],
            event_version=ev["event_version"],
            occurred_at=ev["occurred_at"],
            producer=ev["producer"],
            correlation_id=ev["correlation_id"],
            causation_id=ev["causation_id"],
            payload=ev["payload"],
        ))


def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "Hello A18"
    comm_payload = {
        "comm_id": str(uuid.uuid4()),
        "source": "cli",
        "text": text,
    }
    expected_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()

    wf = GoldenWorkflow()
    result = wf.run(
        comm_payload=comm_payload,
        verification_policy="checksum_match",
        verification_kwargs={"expected_sha256": expected_sha},
    )

    save_result(result)

    print("=== A18 Golden Workflow ===")
    print(f"Business key: {comm_payload['comm_id']}")
    print(f"Task closed: {result['task_closed']}")
    print(f"Verification: {result['verification']['result']} ({result['verification']['reason']})")
    print("\nСобытия:")
    for ev in result["events"]:
        print(f"  [{ev['event_type']}] id={ev['event_id'][:8]} corr={ev['correlation_id'][:8]}")


if __name__ == "__main__":
    main()
