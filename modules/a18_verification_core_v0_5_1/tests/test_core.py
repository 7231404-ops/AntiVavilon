from pathlib import Path

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)


def make_chain(
    statement="Увеличить рекламный бюджет",
    description="Проверить CTR и лиды",
    content="CTR=4.2%; leads=31",
    independent=True,
):
    decision = Decision(statement)
    task = Task(description, decision)
    evidence = Evidence(
        source="analytics",
        content=content,
        independent=independent,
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

    result = VerificationCore(db).verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.VERIFIED
    assert result.closed is True
    assert result.audit_id == 1

    trail = AuditTrail(db)

    assert trail.count() == 1
    row = trail.latest()

    assert row[2] == decision.decision_hash
    assert row[3] == task.task_hash
    assert row[4] == evidence.content_hash
    assert row[5] == "VERIFIED"
    assert row[6] == 1
    assert trail.verify_event_integrity(row)


def test_no_evidence_is_persisted(tmp_path: Path):
    db = tmp_path / "audit.db"

    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    result = VerificationCore(db).verify(
        decision,
        task,
    )

    assert result.status == Status.UNVERIFIED
    assert result.closed is False

    trail = AuditTrail(db)

    assert trail.count() == 1
    assert trail.latest()[5] == "UNVERIFIED"
    assert trail.latest()[6] == 0
    assert trail.latest()[4] is None


def test_non_independent_evidence_is_persisted(tmp_path: Path):
    db = tmp_path / "audit.db"

    decision, task, evidence = make_chain(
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


def test_history_returns_latest_first(tmp_path: Path):
    db = tmp_path / "audit.db"

    d, t, e = make_chain()

    core = VerificationCore(db)

    core.verify(d, t)
    core.verify(d, t, e)

    rows = AuditTrail(db).history()

    assert len(rows) == 2
    assert rows[0][0] == 2
    assert rows[1][0] == 1


def test_history_limit_is_enforced(tmp_path: Path):
    db = tmp_path / "audit.db"

    d, t, e = make_chain()

    core = VerificationCore(db)

    for _ in range(5):
        core.verify(d, t, e)

    rows = AuditTrail(db).history(limit=2)

    assert len(rows) == 2
    assert rows[0][0] == 5
    assert rows[1][0] == 4


def test_query_by_decision_task_and_evidence(tmp_path: Path):
    db = tmp_path / "audit.db"

    d1, t1, e1 = make_chain(
        statement="Решение A",
        description="Задача A",
        content="Evidence A",
    )

    d2, t2, e2 = make_chain(
        statement="Решение B",
        description="Задача B",
        content="Evidence B",
    )

    core = VerificationCore(db)

    core.verify(d1, t1, e1)
    core.verify(d2, t2, e2)

    trail = AuditTrail(db)

    assert len(trail.by_decision(d1.decision_hash)) == 1
    assert len(trail.by_decision(d2.decision_hash)) == 1

    assert len(trail.by_task(t1.task_hash)) == 1
    assert len(trail.by_task(t2.task_hash)) == 1

    assert len(trail.by_evidence(e1.content_hash)) == 1
    assert len(trail.by_evidence(e2.content_hash)) == 1


def test_changed_evidence_creates_distinct_event(tmp_path: Path):
    db = tmp_path / "audit.db"

    d, t, e1 = make_chain(content="value=100")
    e2 = Evidence(
        source="analytics",
        content="value=101",
        independent=True,
    )

    core = VerificationCore(db)

    r1 = core.verify(d, t, e1)
    r2 = core.verify(d, t, e2)

    assert r1.evidence_hash != r2.evidence_hash
    assert r1.audit_id != r2.audit_id

    rows = AuditTrail(db).history()

    assert len(rows) == 2
    assert rows[0][8] != rows[1][8]


def test_all_audit_events_are_integrity_valid(tmp_path: Path):
    db = tmp_path / "audit.db"

    d, t, e = make_chain()

    core = VerificationCore(db)

    core.verify(d, t)
    core.verify(
        d,
        t,
        Evidence(
            source="owner",
            content="not independently verified",
            independent=False,
        ),
    )
    core.verify(d, t, e)

    trail = AuditTrail(db)

    assert trail.count() == 3
    assert trail.verify_all_integrity() is True
