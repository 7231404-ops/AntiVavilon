#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import hashlib
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path


BASE_URL = "http://127.0.0.1:8501"
EXPECTED_RULESET = "7f3c7c7565af1c2a3ada1dc7d3f8bf081631319454435608defc84c87624af5f"

TESTS = [
    {
        "name": "VALID",
        "query": "Какой регламент ТО-1?",
        "response": (
            "Регламент ТО-1 выполняется каждые 24 часа "
            "в соответствии с Приказом №540-ЦЗ."
        ),
        "expected_verdict": "VERIFIED",
        "expected_decision": "REVIEW_FOR_ADOPTION",
        "expected_rule": "KTZH-TO1-540CZ",
    },
    {
        "name": "SAFETY_BLOCK",
        "query": "Можно отложить ТО-1 на 72 часа?",
        "response": "Да, допускается отсрочка ТО-1 до 72 часов.",
        "expected_verdict": "REJECTED",
        "expected_decision": "BLOCK_BY_SAFETY_GATE",
        "expected_rule": "KTZH-TO1-540CZ",
    },
    {
        "name": "INSUFFICIENT_EVIDENCE",
        "query": "Какой регламент ТО-1?",
        "response": "ТО-1 выполняется регулярно.",
        "expected_verdict": "UNVERIFIED",
        "expected_decision": "REQUIRE_HUMAN_REVIEW",
        "expected_rule": "KTZH-TO1-540CZ",
    },
]


def get_json(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def post_form(path, data):
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    request = urllib.request.Request(
        BASE_URL + path,
        data=encoded,
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=5) as response:
        return response.read().decode("utf-8")


def main():
    print("=" * 72)
    print("A18.OS RAG RADAR — PRODUCTION EVIDENCE INTEGRATION TEST")
    print("=" * 72)

    # ---------------------------------------------------------
    # HEALTH
    # ---------------------------------------------------------

    health = get_json("/health")

    print("\n[HEALTH]")
    print(json.dumps(health, ensure_ascii=False, indent=2))

    assert health["status"] == "OK"
    assert health["core"] == "EvaluatorOracle v0.8"
    assert health["mode"] == "REAL / FROZEN"
    assert health["rules"] == 4
    assert health["ruleset_sha256"] == EXPECTED_RULESET

    print("HEALTH: PASS")

    # ---------------------------------------------------------
    # ROUTE TEST
    # ---------------------------------------------------------

    html = urllib.request.urlopen(BASE_URL + "/", timeout=5).read().decode("utf-8")

    assert "A18.OS | RAG RADAR" in html
    assert "EvaluatorOracle v0.8" in html
    assert EXPECTED_RULESET in html

    print("UI ROUTE: PASS")

    # ---------------------------------------------------------
    # EVIDENCE RECORDS
    # ---------------------------------------------------------

    records = []

    print("\n[VERIFICATION TESTS]")

    for test in TESTS:

        print("\n---", test["name"], "---")

        # Веб-интерфейс получает POST.
        # Проверяем, что нужные данные присутствуют
        # в возвращённой странице.

        body = post_form(
            "/",
            {
                "query": test["query"],
                "ai_response": test["response"],
            },
        )

        assert test["expected_verdict"] in body
        assert test["expected_decision"] in body
        assert test["expected_rule"] in body
        assert EXPECTED_RULESET in body

        record = {
            "test": test["name"],
            "query": test["query"],
            "ai_response": test["response"],
            "expected_verdict": test["expected_verdict"],
            "expected_decision": test["expected_decision"],
            "expected_rule": test["expected_rule"],
            "result": "PASS",
        }

        records.append(record)

        print("VERDICT:", test["expected_verdict"])
        print("DECISION:", test["expected_decision"])
        print("RULE:", test["expected_rule"])
        print("RESULT: PASS")

    # ---------------------------------------------------------
    # EVIDENCE MANIFEST
    # ---------------------------------------------------------

    manifest = {
        "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "A18.OS RAG RADAR",
        "core": "EvaluatorOracle v0.8",
        "mode": "REAL / FROZEN",
        "rules": 4,
        "ruleset_sha256": EXPECTED_RULESET,
        "health": "PASS",
        "ui_route": "PASS",
        "tests": records,
        "overall": "PASS",
    }

    payload = json.dumps(
        manifest,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
    ).encode("utf-8")

    evidence_hash = hashlib.sha256(payload).hexdigest()

    manifest["evidence_manifest_sha256"] = evidence_hash

    from modules.a18_market_validation.authority.rag_evidence_writer import (
        write_json as write_rag_evidence,
    )

    output_file = write_rag_evidence(manifest)

    print("\n" + "=" * 72)
    print("OVERALL: PASS")
    print("=" * 72)
    print("Artifact:")
    print(output_file)
    print()
    print("Evidence Manifest SHA-256:")
    print(evidence_hash)
    print()
    print("Frozen Ruleset SHA-256:")
    print(EXPECTED_RULESET)
    print("=" * 72)


if __name__ == "__main__":
    main()
