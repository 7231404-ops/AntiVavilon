from modules.a18_verification_core_v0_3.core import (
    Decision,
    Evidence,
    Status,
    Task,
    VerificationCore,
)


def test_decision_has_stable_identity():
    d1 = Decision("Увеличить рекламный бюджет")
    d2 = Decision("Увеличить рекламный бюджет")

    assert d1.decision_hash == d2.decision_hash


def test_task_is_bound_to_decision():
    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и количество лидов", decision)

    assert task.task_hash
    assert task.task_hash == Task(
        "Проверить CTR и количество лидов",
        Decision("Увеличить рекламный бюджет"),
    ).task_hash


def test_full_chain_closes():
    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    evidence = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    result = VerificationCore().verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.VERIFIED
    assert result.closed is True
    assert result.decision_hash == decision.decision_hash
    assert result.task_hash == task.task_hash
    assert result.evidence_hash == evidence.content_hash


def test_no_evidence_does_not_close():
    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    result = VerificationCore().verify(
        decision,
        task,
    )

    assert result.status == Status.UNVERIFIED
    assert result.closed is False
    assert result.decision_hash == decision.decision_hash
    assert result.task_hash == task.task_hash
    assert result.evidence_hash is None


def test_non_independent_evidence_requires_human_review():
    decision = Decision("Увеличить рекламный бюджет")
    task = Task("Проверить CTR и лиды", decision)

    evidence = Evidence(
        source="owner_statement",
        content="Кажется, реклама работает",
        independent=False,
    )

    result = VerificationCore().verify(
        decision,
        task,
        evidence,
    )

    assert result.status == Status.REQUIRE_HUMAN_REVIEW
    assert result.closed is False
    assert result.evidence_hash == evidence.content_hash


def test_changed_evidence_changes_identity():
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

    r1 = VerificationCore().verify(decision, task, e1)
    r2 = VerificationCore().verify(decision, task, e2)

    assert r1.status == Status.VERIFIED
    assert r2.status == Status.VERIFIED
    assert r1.evidence_hash != r2.evidence_hash
