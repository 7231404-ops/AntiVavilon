#!/usr/bin/env python3
"""
A18 PROCESS DUPLICATE RESOLUTION

Read-only duplicate analysis for process_audits.json.

IMPORTANT:
- Does NOT modify process_audits.json.
- Does NOT delete records.
- Produces an analysis report.
- Canonical selection is a recommendation only.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = BASE_DIR / "data" / "market_validation" / "process_audits.json"
REPORT_FILE = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "process_duplicate_analysis.json"
)

FIELDS = [
    "company",
    "process_name",
    "input_data",
    "current_steps",
    "bottleneck",
    "output_decision",
    "expected_change",
]

WEIGHTS = {
    "company": 0.20,
    "process_name": 0.25,
    "input_data": 0.10,
    "current_steps": 0.20,
    "bottleneck": 0.10,
    "output_decision": 0.10,
    "expected_change": 0.05,
}


def normalize(value: object) -> str:
    text = str(value or "").lower()

    text = text.replace("ё", "е")
    text = text.replace("—", "-")
    text = text.replace("–", "-")

    text = re.sub(r'["«»„“”]', "", text)
    text = re.sub(r"[^a-zа-я0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def similarity(a: object, b: object) -> float:
    left = normalize(a)
    right = normalize(b)

    if not left or not right:
        return 0.0

    if left == right:
        return 1.0

    return SequenceMatcher(None, left, right).ratio()


def company_similarity(a: dict, b: dict) -> float:
    return similarity(a.get("company"), b.get("company"))


def process_similarity(a: dict, b: dict) -> float:
    return similarity(a.get("process_name"), b.get("process_name"))


def weighted_similarity(a: dict, b: dict) -> tuple[float, dict]:
    scores = {}
    total = 0.0
    weight_total = 0.0

    for field in FIELDS:
        score = similarity(a.get(field), b.get(field))
        scores[field] = round(score * 100, 2)

        weight = WEIGHTS[field]
        total += score * weight
        weight_total += weight

    result = total / weight_total if weight_total else 0.0

    return round(result * 100, 2), scores


def classify(score: float, company_score: float, process_score: float) -> str:
    """
    Conservative classification.

    High similarity:
        MERGE_CANDIDATE

    Moderate similarity:
        REVIEW

    Low similarity:
        DISTINCT
    """

    if (
        score >= 85
        and company_score >= 85
        and process_score >= 70
    ):
        return "MERGE_CANDIDATE"

    if (
        score >= 70
        and company_score >= 70
        and process_score >= 55
    ):
        return "REVIEW"

    return "DISTINCT"


def canonical_score(record: dict) -> float:
    """
    Prefer records that are:
    - more complete;
    - newer;
    - richer in process description.

    This is only a recommendation.
    """

    completeness = sum(
        1 for field in FIELDS
        if normalize(record.get(field))
    )

    text_volume = sum(
        len(normalize(record.get(field)))
        for field in FIELDS
    )

    try:
        created = datetime.fromisoformat(
            str(record.get("created_at", "")).replace("Z", "+00:00")
        )
        timestamp = created.timestamp()
    except Exception:
        timestamp = 0.0

    return (
        completeness * 1000
        + min(text_volume, 5000)
        + timestamp / 1_000_000
    )


def choose_canonical(records: list[dict]) -> dict:
    ranked = sorted(
        records,
        key=canonical_score,
        reverse=True,
    )

    winner = ranked[0]

    return {
        "recommended_canonical_id": winner.get("id"),
        "ranking": [
            {
                "id": item.get("id"),
                "score": round(canonical_score(item), 2),
            }
            for item in ranked
        ],
    }


def load_records() -> list[dict]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Missing data file: {DATA_FILE}"
        )

    data = json.loads(
        DATA_FILE.read_text(encoding="utf-8")
    )

    if not isinstance(data, list):
        raise ValueError(
            "process_audits.json must contain an array"
        )

    return data


def analyze(records: list[dict]) -> dict:
    pairs = []

    for index, left in enumerate(records):
        for right in records[index + 1:]:
            score, fields = weighted_similarity(left, right)

            company_score = company_similarity(left, right) * 100
            process_score = process_similarity(left, right) * 100

            classification = classify(
                score,
                company_score,
                process_score,
            )

            if classification == "DISTINCT":
                continue

            canonical = choose_canonical(
                [left, right]
            )

            pairs.append(
                {
                    "left_id": left.get("id"),
                    "right_id": right.get("id"),
                    "company_similarity": round(
                        company_score, 2
                    ),
                    "process_similarity": round(
                        process_score, 2
                    ),
                    "weighted_similarity": score,
                    "classification": classification,
                    "field_similarity": fields,
                    "canonical_recommendation": canonical,
                }
            )

    return {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "source": str(
            DATA_FILE.relative_to(BASE_DIR)
        ),

        "read_only": True,

        "records_analyzed": len(records),

        "candidate_pairs": pairs,
    }


def print_report(report: dict) -> None:
    print("=== A18 PROCESS DUPLICATE ANALYSIS ===")
    print(
        f"Records analyzed: "
        f"{report['records_analyzed']}"
    )
    print(
        f"Candidate pairs: "
        f"{len(report['candidate_pairs'])}"
    )
    print()

    if not report["candidate_pairs"]:
        print("NO DUPLICATE CANDIDATES")
        return

    for item in report["candidate_pairs"]:
        print("--- CANDIDATE PAIR ---")

        print(
            f"IDs: "
            f"{item['left_id']} ↔ "
            f"{item['right_id']}"
        )

        print(
            f"Company similarity: "
            f"{item['company_similarity']}%"
        )

        print(
            f"Process similarity: "
            f"{item['process_similarity']}%"
        )

        print(
            f"Weighted similarity: "
            f"{item['weighted_similarity']}%"
        )

        print(
            f"Classification: "
            f"{item['classification']}"
        )

        recommendation = (
            item["canonical_recommendation"]
        )

        print(
            "Recommended canonical: "
            f"ID {recommendation['recommended_canonical_id']}"
        )

        print("Field similarity:")

        for field, score in item[
            "field_similarity"
        ].items():
            print(
                f"  {field}: {score}%"
            )

        print()


def save_report(report: dict) -> None:
    REPORT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_FILE.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "A18 read-only process duplicate analysis"
        )
    )

    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not save JSON report",
    )

    args = parser.parse_args()

    try:
        records = load_records()
        report = analyze(records)

        print_report(report)

        if not args.no_save:
            save_report(report)

            print(
                "REPORT: "
                f"{REPORT_FILE.relative_to(BASE_DIR)}"
            )

        print()
        print("READ-ONLY: PASS")

        return 0

    except Exception as exc:
        print(
            f"ERROR: {type(exc).__name__}: {exc}"
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
