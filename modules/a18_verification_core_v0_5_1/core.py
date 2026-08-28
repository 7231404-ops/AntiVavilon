"""
A18 Verification Core v0.5

Decision -> Task -> Evidence -> Verification
        -> Persistent Audit Trail
        -> Audit Query & Verification History

v0.5 preserves the v0.4 verification contract and adds
read-only audit history/query capabilities.

Core principle:
No evidence -> no verification -> no automatic closure.

Audit principle:
Every verification attempt produces a persistent audit event.

Query principle:
Audit history is read-only and does not alter verification state.
"""

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Optional


class Status(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    REQUIRE_HUMAN_REVIEW = "REQUIRE_HUMAN_REVIEW"


@dataclass(frozen=True)
class Decision:
    statement: str

    @property
    def decision_hash(self) -> str:
        return hashlib.sha256(
            self.statement.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class Task:
    description: str
    decision: Decision

    @property
    def task_hash(self) -> str:
        payload = (
            self.decision.decision_hash
            + "|"
            + self.description
        )
        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class Evidence:
    source: str
    content: str
    independent: bool = False

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(
            self.content.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class VerificationResult:
    status: Status
    reason: str
    closed: bool = False
    decision_hash: Optional[str] = None
    task_hash: Optional[str] = None
    evidence_hash: Optional[str] = None
    audit_id: Optional[int] = None


class AuditTrail:

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS audit_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        decision_hash TEXT NOT NULL,
        task_hash TEXT NOT NULL,
        evidence_hash TEXT,
        status TEXT NOT NULL,
        closed INTEGER NOT NULL,
        reason TEXT NOT NULL,
        event_id TEXT NOT NULL UNIQUE,
        event_hash TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_audit_decision
        ON audit_events(decision_hash);

    CREATE INDEX IF NOT EXISTS idx_audit_task
        ON audit_events(task_hash);

    CREATE INDEX IF NOT EXISTS idx_audit_evidence
        ON audit_events(evidence_hash);
    """

    COLUMNS = (
        "id",
        "decision_hash",
        "task_hash",
        "evidence_hash",
        "status",
        "closed",
        "reason",
        "event_hash",
        "created_at",
    )

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

        with sqlite3.connect(self.path) as db:
            db.executescript(self.SCHEMA)

    @staticmethod
    def event_hash(
        event_id: str,
        decision_hash: str,
        task_hash: str,
        evidence_hash: Optional[str],
        status: Status,
        closed: bool,
        reason: str,
    ) -> str:
        payload = json.dumps(
            {
                "event_id": event_id,
                "decision_hash": decision_hash,
                "task_hash": task_hash,
                "evidence_hash": evidence_hash,
                "status": status.value,
                "closed": closed,
                "reason": reason,
            },
            sort_keys=True,
            ensure_ascii=False,
        )

        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()

    def record(self, result: VerificationResult) -> int:
        event_id = str(uuid.uuid4())

        event_hash = self.event_hash(
            event_id,
            result.decision_hash or "",
            result.task_hash or "",
            result.evidence_hash,
            result.status,
            result.closed,
            result.reason,
        )

        with sqlite3.connect(self.path) as db:
            cursor = db.execute(
                """
                INSERT INTO audit_events (
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    result.decision_hash or "",
                    result.task_hash or "",
                    result.evidence_hash,
                    result.status.value,
                    int(result.closed),
                    result.reason,
                    event_hash,
                ),
            )

            return int(cursor.lastrowid)

    def count(self) -> int:
        with sqlite3.connect(self.path) as db:
            return int(
                db.execute(
                    "SELECT COUNT(*) FROM audit_events"
                ).fetchone()[0]
            )

    def latest(self):
        with sqlite3.connect(self.path) as db:
            return db.execute(
                """
                SELECT
                    id,
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash,
                    created_at
                FROM audit_events
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()

    def history(self, limit: int = 100):
        if limit < 1:
            raise ValueError("limit must be >= 1")

        with sqlite3.connect(self.path) as db:
            return db.execute(
                """
                SELECT
                    id,
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash,
                    created_at
                FROM audit_events
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def by_decision(self, decision_hash: str):
        with sqlite3.connect(self.path) as db:
            return db.execute(
                """
                SELECT
                    id,
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash,
                    created_at
                FROM audit_events
                WHERE decision_hash = ?
                ORDER BY id ASC
                """,
                (decision_hash,),
            ).fetchall()

    def by_task(self, task_hash: str):
        with sqlite3.connect(self.path) as db:
            return db.execute(
                """
                SELECT
                    id,
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash,
                    created_at
                FROM audit_events
                WHERE task_hash = ?
                ORDER BY id ASC
                """,
                (task_hash,),
            ).fetchall()

    def by_evidence(self, evidence_hash: str):
        with sqlite3.connect(self.path) as db:
            return db.execute(
                """
                SELECT
                    id,
                    event_id,
                    decision_hash,
                    task_hash,
                    evidence_hash,
                    status,
                    closed,
                    reason,
                    event_hash,
                    created_at
                FROM audit_events
                WHERE evidence_hash = ?
                ORDER BY id ASC
                """,
                (evidence_hash,),
            ).fetchall()

    def verify_event_integrity(self, row) -> bool:
        if len(row) != 10:
            return False

        (
            _id,
            event_id,
            decision_hash,
            task_hash,
            evidence_hash,
            status,
            closed,
            reason,
            stored_hash,
            _created_at,
        ) = row

        try:
            status_enum = Status(status)
        except ValueError:
            return False

        expected_hash = self.event_hash(
            event_id,
            decision_hash,
            task_hash,
            evidence_hash,
            status_enum,
            bool(closed),
            reason,
        )

        return stored_hash == expected_hash

    def verify_all_integrity(self) -> bool:
        rows = self.history(limit=1_000_000)

        return all(
            self.verify_event_integrity(row)
            for row in rows
        )


class VerificationCore:

    VERSION = "0.5"

    def __init__(
        self,
        audit_path: str | Path = "data/a18_verification_audit.db",
    ):
        self.audit = AuditTrail(audit_path)

    @staticmethod
    def _with_audit_id(
        result: VerificationResult,
        audit_id: int,
    ) -> VerificationResult:
        return VerificationResult(
            **{
                **result.__dict__,
                "audit_id": audit_id,
            }
        )

    def _record(self, result: VerificationResult):
        audit_id = self.audit.record(result)
        return self._with_audit_id(result, audit_id)

    def verify(
        self,
        decision: Decision,
        task: Task,
        evidence: Optional[Evidence] = None,
    ) -> VerificationResult:

        decision_hash = decision.decision_hash
        task_hash = task.task_hash

        if task.decision.decision_hash != decision_hash:
            return self._record(
                VerificationResult(
                    status=Status.REJECTED,
                    reason="Task is not bound to supplied decision",
                    closed=False,
                    decision_hash=decision_hash,
                    task_hash=task_hash,
                )
            )

        if evidence is None:
            return self._record(
                VerificationResult(
                    status=Status.UNVERIFIED,
                    reason="No evidence supplied",
                    closed=False,
                    decision_hash=decision_hash,
                    task_hash=task_hash,
                )
            )

        evidence_hash = evidence.content_hash

        if not evidence.content.strip():
            return self._record(
                VerificationResult(
                    status=Status.UNVERIFIED,
                    reason="Evidence is empty",
                    closed=False,
                    decision_hash=decision_hash,
                    task_hash=task_hash,
                    evidence_hash=evidence_hash,
                )
            )

        if not evidence.independent:
            return self._record(
                VerificationResult(
                    status=Status.REQUIRE_HUMAN_REVIEW,
                    reason="Evidence is not independently verified",
                    closed=False,
                    decision_hash=decision_hash,
                    task_hash=task_hash,
                    evidence_hash=evidence_hash,
                )
            )

        return self._record(
            VerificationResult(
                status=Status.VERIFIED,
                reason="Decision task has independently verifiable evidence",
                closed=True,
                decision_hash=decision_hash,
                task_hash=task_hash,
                evidence_hash=evidence_hash,
            )
        )
