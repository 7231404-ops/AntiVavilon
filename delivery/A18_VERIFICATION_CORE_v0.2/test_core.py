from modules.a18_verification_core_v0_2.core import (
    Claim,
    Evidence,
    Status,
    VerificationCore,
    reproducibility_check,
)


def test_independent_runs_are_reproducible():
    evidence1 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    evidence2 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    core1 = VerificationCore()
    core2 = VerificationCore()

    result1 = core1.verify(
        Claim("Реклама работает", evidence1)
    )

    result2 = core2.verify(
        Claim("Реклама работает", evidence2)
    )

    assert result1.status == Status.VERIFIED
    assert result2.status == Status.VERIFIED
    assert result1.closed is True
    assert result2.closed is True

    assert reproducibility_check(result1, result2) is True


def test_same_evidence_has_same_hash():
    evidence1 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    evidence2 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    assert evidence1.content_hash == evidence2.content_hash


def test_changed_evidence_breaks_identity():
    evidence1 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    evidence2 = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=32",
        independent=True,
    )

    core1 = VerificationCore()
    core2 = VerificationCore()

    result1 = core1.verify(
        Claim("Реклама работает", evidence1)
    )

    result2 = core2.verify(
        Claim("Реклама работает", evidence2)
    )

    assert result1.status == Status.VERIFIED
    assert result2.status == Status.VERIFIED

    assert result1.evidence_hash != result2.evidence_hash
    assert reproducibility_check(result1, result2) is False


def test_non_independent_evidence_does_not_close():
    evidence = Evidence(
        source="owner_statement",
        content="По моему мнению всё хорошо",
        independent=False,
    )

    result = VerificationCore().verify(
        Claim("Реклама работает", evidence)
    )

    assert result.status == Status.REQUIRE_HUMAN_REVIEW
    assert result.closed is False


def test_no_evidence_does_not_close():
    result = VerificationCore().verify(
        Claim("Реклама работает")
    )

    assert result.status == Status.UNVERIFIED
    assert result.closed is False
    assert result.evidence_hash is None
