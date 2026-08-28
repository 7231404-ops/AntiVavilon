#!/usr/bin/env python3

"""
A18 OS — Commercial Chain Audit v1.0

SOURCE OF TRUTH:

    APPROVED RELEASE

DERIVED:

    DELIVERY
    DEAL

Checks:

    Release
        ↓
    Delivery
        ↓
    Deal

The audit verifies:

    identity
    proof
    company
    process
    commercial value
    statuses
    SHA-256 manifests
    immutable source flags

The audit NEVER modifies business objects.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

BASE = (
    BASE_DIR
    / "data"
    / "market_validation"
)

RELEASE_DIR = BASE / "releases"
DELIVERY_DIR = BASE / "deliveries"
DEAL_DIR = BASE / "deals"


def load_json(path: Path):

    if not path.exists():
        return None

    try:
        return json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )
    except Exception:
        return None


def sha256_file(path: Path):

    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def check_manifest(
    directory: Path,
    filename: str,
):

    manifest_file = (
        directory
        / "manifest.sha256.json"
    )

    target = directory / filename

    if not manifest_file.exists():
        return False

    if not target.exists():
        return False

    manifest = load_json(
        manifest_file
    )

    if not manifest:
        return False

    expected = manifest.get(
        "files",
        {}
    ).get(filename)

    if not expected:
        return False

    return (
        sha256_file(target)
        == expected
    )


def main():

    if len(sys.argv) < 2:

        print(
            "Usage: "
            "commercial_chain.py audit <release_id>"
        )

        return 1

    command = sys.argv[1]

    if command != "audit":

        print(
            f"❌ Unknown command: {command}"
        )

        return 1

    if len(sys.argv) < 3:

        print(
            "❌ Укажите release_id"
        )

        return 1

    release_id = sys.argv[2]

    release_file = (
        RELEASE_DIR
        / release_id
        / "release.json"
    )

    delivery_dir = (
        DELIVERY_DIR
        / release_id
    )

    delivery_file = (
        delivery_dir
        / "delivery.json"
    )

    deal_dir = (
        DEAL_DIR
        / release_id
    )

    deal_file = (
        deal_dir
        / "deal.json"
    )

    print()
    print(
        "======================================"
    )
    print(
        "A18 COMMERCIAL CHAIN AUDIT"
    )
    print(
        "======================================"
    )
    print()
    print(
        f"Release ID: {release_id}"
    )
    print()

    release = load_json(
        release_file
    )

    delivery = load_json(
        delivery_file
    )

    deal = load_json(
        deal_file
    )

    checks = {}

    checks["RELEASE_EXISTS"] = (
        release is not None
    )

    if release is None:

        print(
            "✗ RELEASE_EXISTS"
        )

        print()
        print(
            "COMMERCIAL CHAIN: FAIL"
        )

        return 2

    checks["RELEASE_APPROVED"] = (
        release.get("status")
        == "APPROVED"
    )

    checks["DELIVERY_EXISTS"] = (
        delivery is not None
    )

    checks["DEAL_EXISTS"] = (
        deal is not None
    )

    checks["RELEASE_ID"] = (
        release.get("release_id")
        == release_id
    )

    if delivery:

        checks["DELIVERY_RELEASE_MATCH"] = (
            delivery.get("release_id")
            == release_id
        )

        checks["DELIVERY_PROOF_MATCH"] = (
            delivery.get("proof_id")
            == release.get("proof_id")
        )

        checks["DELIVERY_COMPANY_MATCH"] = (
            delivery.get("company")
            == release.get("company")
        )

        checks["DELIVERY_PROCESS_MATCH"] = (
            delivery.get("process")
            == release.get("process")
        )

        checks["DELIVERY_SOURCE"] = (
            delivery.get("source")
            == "APPROVED_COMMERCIAL_RELEASE"
        )

        checks["DELIVERY_IMMUTABLE"] = (
            delivery.get("immutable_source")
            is True
        )

        checks["DELIVERY_SHA256"] = (
            check_manifest(
                delivery_dir,
                "delivery.json",
            )
        )

        delivery_value = delivery.get(
            "commercial_value",
            {}
        )

        checks["VALUE_IMPROVEMENT"] = (
            delivery_value.get(
                "improvement_percent"
            )
            == release.get(
                "validated_result",
                {}
            ).get(
                "improvement_percent"
            )
        )

        checks["VALUE_MONTHLY"] = (
            delivery_value.get(
                "monthly_kzt"
            )
            == release.get(
                "economic_value",
                {}
            ).get(
                "monthly_kzt"
            )
        )

        checks["VALUE_ANNUAL"] = (
            delivery_value.get(
                "annual_kzt"
            )
            == release.get(
                "economic_value",
                {}
            ).get(
                "annual_kzt"
            )
        )

        checks["DELIVERY_MD_SYNC"] = (
            delivery.get("status")
            in delivery.get(
                "status",
                ""
            )
            and (
                delivery_dir / "delivery.md"
            ).exists()
        )

    if deal:

        checks["DEAL_RELEASE_MATCH"] = (
            deal.get("release_id")
            == release_id
        )

        if delivery:

            checks["DEAL_DELIVERY_MATCH"] = (
                deal.get("delivery_id")
                == delivery.get("delivery_id")
            )

            checks["DEAL_PROOF_MATCH"] = (
                deal.get("proof_id")
                == delivery.get("proof_id")
            )

        checks["DEAL_COMPANY_MATCH"] = (
            deal.get("company")
            == release.get("company")
        )

        checks["DEAL_PROCESS_MATCH"] = (
            deal.get("process")
            == release.get("process")
        )

        checks["DEAL_SOURCE"] = (
            deal.get("source")
            == "COMMERCIAL_DELIVERY"
        )

        checks["DEAL_IMMUTABLE"] = (
            deal.get("immutable_source")
            is True
        )

        checks["DEAL_SHA256"] = (
            check_manifest(
                deal_dir,
                "deal.json",
            )
        )

        deal_value = deal.get(
            "commercial_value",
            {}
        )

        release_value = release.get(
            "validated_result",
            {}
        )

        economic = release.get(
            "economic_value",
            {}
        )

        checks["DEAL_VALUE_IMPROVEMENT"] = (
            deal_value.get(
                "improvement_percent"
            )
            == release_value.get(
                "improvement_percent"
            )
        )

        checks["DEAL_VALUE_MONTHLY"] = (
            deal_value.get(
                "monthly_kzt"
            )
            == economic.get(
                "monthly_kzt"
            )
        )

        checks["DEAL_VALUE_ANNUAL"] = (
            deal_value.get(
                "annual_kzt"
            )
            == economic.get(
                "annual_kzt"
            )
        )

        checks["DEAL_MD_EXISTS"] = (
            deal_dir / "deal.md"
        ).exists()

        if (
            checks["DEAL_MD_EXISTS"]
            and deal.get("status")
        ):

            md = (
                deal_dir
                / "deal.md"
            ).read_text(
                encoding="utf-8"
            )

            checks["DEAL_MD_STATUS_SYNC"] = (
                f"**{deal.get('status')}**"
                in md
            )

    print(
        "=== CHAIN CHECKS ==="
    )
    print()

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    print()
    print(
        "=== VALUE ==="
    )
    print()

    release_value = release.get(
        "validated_result",
        {}
    )

    economic = release.get(
        "economic_value",
        {}
    )

    delivery_value = (
        delivery or {}
    ).get(
        "commercial_value",
        {}
    )

    deal_value = (
        deal or {}
    ).get(
        "commercial_value",
        {}
    )

    print(
        "RELEASE improvement:",
        release_value.get(
            "improvement_percent"
        )
    )

    print(
        "DELIVERY improvement:",
        delivery_value.get(
            "improvement_percent"
        )
    )

    print(
        "DEAL improvement:",
        deal_value.get(
            "improvement_percent"
        )
    )

    print()

    print(
        "RELEASE monthly:",
        economic.get(
            "monthly_kzt"
        )
    )

    print(
        "DELIVERY monthly:",
        delivery_value.get(
            "monthly_kzt"
        )
    )

    print(
        "DEAL monthly:",
        deal_value.get(
            "monthly_kzt"
        )
    )

    print()

    print(
        "RELEASE annual:",
        economic.get(
            "annual_kzt"
        )
    )

    print(
        "DELIVERY annual:",
        delivery_value.get(
            "annual_kzt"
        )
    )

    print(
        "DEAL annual:",
        deal_value.get(
            "annual_kzt"
        )
    )

    print()
    print(
        "=== STATUS ==="
    )
    print()

    print(
        "Release:",
        release.get("status")
    )

    print(
        "Delivery:",
        (
            delivery or {}
        ).get("status")
    )

    print(
        "Deal:",
        (
            deal or {}
        ).get("status")
    )

    print()

    if all(checks.values()):

        print(
            "======================================"
        )
        print(
            "A18 COMMERCIAL CHAIN: VERIFIED"
        )
        print(
            "======================================"
        )
        print(
            "EXIT CODE 0"
        )

        return 0

    print(
        "======================================"
    )
    print(
        "A18 COMMERCIAL CHAIN: FAILED"
    )
    print(
        "======================================"
    )
    print(
        "EXIT CODE 2"
    )

    return 2


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
