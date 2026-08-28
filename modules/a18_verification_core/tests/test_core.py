from modules.a18_verification_core.core import (
    Claim,
    Evidence,
    Status,
    VerificationCore,
)


core = VerificationCore()


def test_no_evidence():
    claim = Claim("Реклама работает")

    result = core.verify(claim)

    assert result.status == Status.UNVERIFIED
    assert result.closed is False


def test_empty_evidence():
    claim = Claim(
        "Реклама работает",
        Evidence(
            source="analytics",
            content="",
            independent=True,
        ),
    )

    result = core.verify(claim)

    assert result.status == Status.UNVERIFIED
    assert result.closed is False


def test_non_independent_evidence():
    claim = Claim(
        "Реклама работает",
        Evidence(
            source="owner_statement",
            content="По моему мнению всё хорошо",
            independent=False,
        ),
    )

    result = core.verify(claim)

    assert result.status == Status.REQUIRE_HUMAN_REVIEW
    assert result.closed is False


def test_independent_evidence():
    claim = Claim(
        "Реклама работает",
        Evidence(
            source="analytics",
            content="CTR=4.2%; leads=31",
            independent=True,
        ),
    )

    result = core.verify(claim)

    assert result.status == Status.VERIFIED
    assert result.closed is True


def test_reproducibility_gate():
    evidence = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    claim1 = Claim("Реклама работает", evidence)
    claim2 = Claim("Реклама работает", evidence)

    result1 = core.verify(claim1)
    result2 = core.verify(claim2)

    assert result1.status == result2.status
    assert result1.closed == result2.closed


def test_evidence_hash_reproducibility():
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


def test_evidence_tamper_detection():
    original = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    modified = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=32",
        independent=True,
    )

    assert original.content_hash != modified.content_hash

def test_verification_binds_to_evidence_hash():
    evidence = Evidence(
        source="analytics",
        content="CTR=4.2%; leads=31",
        independent=True,
    )

    claim = Claim("Реклама работает", evidence)

    result = core.verify(claim)

    assert result.status == Status.VERIFIED
    assert result.closed is True
    assert result.evidence_hash == evidence.content_hash


def test_verification_hash_changes_when_evidence_changes():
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

    result1 = core.verify(Claim("Реклама работает", evidence1))
    result2 = core.verify(Claim("Реклама работает", evidence2))

    assert result1.status == Status.VERIFIED
    assert result2.status == Status.VERIFIED

    assert result1.evidence_hash == evidence1.content_hash
    assert result2.evidence_hash == evidence2.content_hash

    assert result1.evidence_hash != result2.evidence_hash

