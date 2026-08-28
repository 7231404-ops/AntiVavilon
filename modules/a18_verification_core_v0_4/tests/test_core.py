from pathlib import Path

from modules.a18_verification_core_v0_4.core import (
    AuditTrail,
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)


def make_chain():
    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    evidence = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    return decision, task, evidence


def test_decision_identity_is_stable():
    assert (
        Decision("Увеличить рекламный бюджет").decision_hash
        == Decision("Увеличить рекламный бюджет").decision_hash
    )


def test_task_identity_is_bound_to_decision():
    d1 = Decision("Увеличить рекламный бюджет")
    d2 = Decision("Снизить рекламный бюджет")

    t1 = Task("Проверить CTR и лиды", d1)
    t2 = Task("Проверить CTR и лиды", d2)

    assert t1.task_hash != t2.task_hash


def test_verified_chain_is_persisted(tmp_path: Path):
    db = tmp_path / "audit.db"
    decision, task, evidence = make_chain()

    core = VerificationCore(db)
    result = core.verify(decision, task, evidence)

    assert result.status == Status.VERIFIED
    assert result.closed is True
    assert result.audit_id == 1

    trail = AuditTrail(db)

    assert trail.count() == 1

    row = trail.latest()

    assert row[0] == 1
    assert row[1] == decision.decision_hash
    assert row[2] == task.task_hash
    assert row[3] == evidence.content_hash
    assert row[4] == "VERIFIED"
    assert row[5] == 1
    assert row[7]


def test_no_evidence_is_persisted(tmp_path: Path):
    db = tmp_path / "audit.db"

    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    result = VerificationCore(db).verify(decision, task)

    assert result.status == Status.UNVERIFIED
    assert result.closed is False

    trail = AuditTrail(db)
    assert trail.count() == 1

    row = trail.latest()

    assert row[4] == "UNVERIFIED"
    assert row[5] == 0
    assert row[3] is None


def test_non_independent_evidence_is_persisted(tmp_path: Path):
    db = tmp_path / "audit.db"

    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    evidence = Evidence(
        source="owner_statement",
        content="Кажется, реклама работает",
        independent=False,
    )

    result = VerificationCore(db).verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.REQUIRE_HUMAN_REVIEW
    assert result.closed is False

    assert AuditTrail(db).count() == 1


def test_multiple_events_survive_reopen(tmp_path: Path):
    db = tmp_path / "audit.db"
    decision, task, evidence = make_chain()

    core = VerificationCore(db)

    first = core.verify(decision, task)
    second = core.verify(decision, task, evidence)

    assert first.audit_id == 1
    assert second.audit_id == 2

    reopened = AuditTrail(db)

    assert reopened.count() == 2
    assert reopened.latest()[0] == 2


def test_changed_evidence_creates_distinct_audit_event(tmp_path: Path):
    db = tmp_path / "audit.db"

    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    e1 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    e2 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=32",
        independent=True,
    )

    core = VerificationCore(db)

    r1 = core.verify(decision, task, e1)
    r2 = core.verify(decision, task, e2)

    assert r1.evidence_hash != r2.evidence_hash
    assert r1.audit_id != r2.audit_id
    assert AuditTrail(db).count() == 2
