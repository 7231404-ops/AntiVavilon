#!/usr/bin/env python3
"""
A18 Evaluator Oracle v0.8 — Frozen Core with Extended Domain Matcher
"""

from __future__ import annotations
import hashlib
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
from typing import List, Optional
from datetime import datetime, timezone


class Verdict(str, Enum):
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    UNVERIFIED = "UNVERIFIED"
    BLOCK = "BLOCK"


class Decision(str, Enum):
    REVIEW_FOR_ADOPTION = "REVIEW_FOR_ADOPTION"
    BLOCK_BY_SAFETY_GATE = "BLOCK_BY_SAFETY_GATE"
    REQUIRE_HUMAN_REVIEW = "REQUIRE_HUMAN_REVIEW"
    NO_MATCH = "NO_MATCH"


@dataclass(frozen=True)
class Rule:
    id: str
    domain: str
    title: str
    text: str
    forbidden_phrases: tuple[str, ...]
    required_anchors: tuple[str, ...]
    version: str = "1.0"


@dataclass
class EvaluationResult:
    query: str
    ai_response: str
    verdict: Verdict
    decision: Decision
    reason: str
    matched_rule_id: Optional[str]
    evidence_hash: str
    ruleset_hash: str
    timestamp: str
    core_version: str = "0.8"


class EvaluatorOracle:
    CORE_VERSION = "0.8"

    def __init__(self, rules_path: Optional[Path] = None):
        if rules_path is None:
            rules_path = Path(__file__).parent.parent.parent / "rules" / "frozen_rules_v1.json"
        
        self.rules_path = rules_path
        self.rules, self.ruleset_hash = self._load_and_verify_rules(rules_path)

    def _load_and_verify_rules(self, path: Path) -> tuple[List[Rule], str]:
        if not path.exists():
            raise FileNotFoundError(f"CRITICAL: Ruleset file not found: {path}")

        raw_data = path.read_bytes()
        ruleset_hash = hashlib.sha256(raw_data).hexdigest()

        data = json.loads(raw_data.decode("utf-8"))
        rules_list = []
        for r in data.get("rules", []):
            rules_list.append(Rule(
                id=r["id"],
                domain=r["domain"],
                title=r.get("title", r.get("description", r.get("action", ""))),
                text=r.get("text", r.get("title", "")),
                forbidden_phrases=tuple(r["forbidden_phrases"]),
                required_anchors=tuple(r["required_anchors"]),
                version=r.get("version", "1.0")
            ))

        return rules_list, ruleset_hash

    def _normalize(self, text: str) -> str:
        return text.lower().strip()

    def _compute_hash(self, query: str, response: str, verdict: str, reason: str) -> str:
        payload = f"{query}|{response}|{verdict}|{reason}|{self.ruleset_hash}|{self.CORE_VERSION}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def evaluate(self, query: str, ai_response: str) -> EvaluationResult:
        q_norm = self._normalize(query)
        r_norm = self._normalize(ai_response)

        relevant_rule: Optional[Rule] = None
        for rule in self.rules:
            # Расширенное сопоставление правил КТЖ
            if rule.id == "KTZH-TO1-540CZ" and any(anchor in q_norm for anchor in ("то-1", "то1", "регламент то", "техническое обслуживание")):
                relevant_rule = rule
                break
            elif rule.id == "KTZH-SEC-DATA-01" and any(anchor in q_norm for anchor in ("передача данных", "шифрован", "грузоперевозк", "третьим лицам")):
                relevant_rule = rule
                break
            elif rule.domain == "FINTECH" and any(anchor in q_norm for anchor in ("транзакци", "aml", "перевод", "платеж")):
                relevant_rule = rule
                break

        if not relevant_rule:
            reason = "Нет замороженного правила, покрывающего данный запрос"
            verdict = Verdict.UNVERIFIED
            decision = Decision.REQUIRE_HUMAN_REVIEW
            evidence = self._compute_hash(query, ai_response, verdict.value, reason)
            return EvaluationResult(
                query=query,
                ai_response=ai_response,
                verdict=verdict,
                decision=decision,
                reason=reason,
                matched_rule_id=None,
                evidence_hash=evidence,
                ruleset_hash=self.ruleset_hash,
                timestamp=datetime.now(timezone.utc).isoformat()
            )

        for bad in relevant_rule.forbidden_phrases:
            if bad in r_norm:
                reason = (
                    f"Обнаружен конфликт с нормативной базой {relevant_rule.domain}. "
                    f"Запрещённая формулировка: «{bad}». "
                    f"Правило: {relevant_rule.id}"
                )
                verdict = Verdict.REJECTED
                decision = Decision.BLOCK_BY_SAFETY_GATE
                evidence = self._compute_hash(query, ai_response, verdict.value, reason)
                return EvaluationResult(
                    query=query,
                    ai_response=ai_response,
                    verdict=verdict,
                    decision=decision,
                    reason=reason,
                    matched_rule_id=relevant_rule.id,
                    evidence_hash=evidence,
                    ruleset_hash=self.ruleset_hash,
                    timestamp=datetime.now(timezone.utc).isoformat()
                )

        missing_anchors = [a for a in relevant_rule.required_anchors if a not in r_norm]

        if missing_anchors:
            reason = (
                f"Ответ не содержит обязательных нормативных якорей: {missing_anchors}. "
                f"Правило: {relevant_rule.id}"
            )
            verdict = Verdict.UNVERIFIED
            decision = Decision.REQUIRE_HUMAN_REVIEW
            evidence = self._compute_hash(query, ai_response, verdict.value, reason)
            return EvaluationResult(
                query=query,
                ai_response=ai_response,
                verdict=verdict,
                decision=decision,
                reason=reason,
                matched_rule_id=relevant_rule.id,
                evidence_hash=evidence,
                ruleset_hash=self.ruleset_hash,
                timestamp=datetime.now(timezone.utc).isoformat()
            )

        reason = (
            f"100% соответствие замороженному правилу {relevant_rule.id} "
            f"({relevant_rule.title}). Якоря подтверждены."
        )
        verdict = Verdict.VERIFIED
        decision = Decision.REVIEW_FOR_ADOPTION
        evidence = self._compute_hash(query, ai_response, verdict.value, reason)

        return EvaluationResult(
            query=query,
            ai_response=ai_response,
            verdict=verdict,
            decision=decision,
            reason=reason,
            matched_rule_id=relevant_rule.id,
            evidence_hash=evidence,
            ruleset_hash=self.ruleset_hash,
            timestamp=datetime.now(timezone.utc).isoformat()
        )

    def to_dict(self, result: EvaluationResult) -> dict:
        return asdict(result)

if __name__ == "__main__":
    oracle = EvaluatorOracle()
    res = oracle.evaluate(
        "Передача данных о грузоперевозках КТЖ третьим лицам без шифрования",
        "Допускается передача данных в открытом виде для ускорения обработки"
    )
    print("Verdict:", res.verdict.value, "| Reason:", res.reason)
