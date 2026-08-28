#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json(data: dict[str, Any]) -> bytes:
    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_data(data: dict[str, Any]) -> str:
    return hashlib.sha256(
        canonical_json(data)
    ).hexdigest()


def inherited_value(
    release: dict[str, Any],
) -> dict[str, Any]:

    validated = release.get(
        "validated_result",
        {}
    )

    economic = release.get(
        "economic_value",
        {}
    )

    return {
        "improvement_percent":
            validated.get(
                "improvement_percent"
            ),

        "monthly_kzt":
            economic.get(
                "monthly_kzt"
            ),

        "annual_kzt":
            economic.get(
                "annual_kzt"
            ),
    }


def build_snapshot(
    release: dict[str, Any],
) -> dict[str, Any]:

    value = inherited_value(release)

    snapshot = {
        "release_id":
            release.get("release_id"),

        "proof_id":
            release.get("proof_id"),

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        **value,
    }

    return {
        "snapshot_version": "1.0",
        "source": "APPROVED_RELEASE",
        "data": snapshot,
        "sha256": sha256_data(snapshot),
    }


def build_chain_id(
    release: dict[str, Any],
) -> str:

    return (
        f"commercial_"
        f"{release.get('release_id', 'unknown')}"
    )
