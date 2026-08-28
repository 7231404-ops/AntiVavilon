#!/usr/bin/env python3

"""
A18 OS — Commercial Offer Engine v1.1

Создаёт коммерческое предложение ТОЛЬКО
на основании VERIFIED Commercial Proof Package.

SOURCE OF TRUTH:

    data/market_validation/proof/<proof_id>/

Pipeline:

    VERIFIED PROOF
          ↓
    COMMERCIAL OFFER
          ↓
    offer.json
    offer.md
    manifest.sha256.json

Никаких прямых обращений к:

    pilots.json
    case_studies.json
    roi_models.json

после загрузки Proof Package.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

PROOF_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "proof"
)

OFFER_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "offers"
)


# ============================================================
# UTILS
# ============================================================

def load_json(path: Path):

    if not path.exists():
        return None

    try:
        return json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )
    except Exception as exc:
        print(
            f"❌ JSON ERROR: {path}: {exc}"
        )
        return None


def write_json(path: Path, data):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )


def sha256_file(path: Path) -> str:

    h = hashlib.sha256()

    with path.open("rb") as f:

        for chunk in iter(
            lambda: f.read(1024 * 1024),
            b""
        ):
            h.update(chunk)

    return h.hexdigest()


def format_money(value):

    return (
        f"{float(value):,.0f}"
        .replace(",", " ")
    )


# ============================================================
# VERIFIED PROOF
# ============================================================

def load_verified_proof(proof_id: str):

    directory = PROOF_DIR / proof_id

    proof_file = directory / "proof.json"
    manifest_file = directory / "manifest.sha256.json"
    proof_md_file = directory / "proof.md"

    print()
    print("=== A18 VERIFIED PROOF CHECK ===")
    print()
    print(f"Proof ID: {proof_id}")

    # --------------------------------------------------------
    # Files
    # --------------------------------------------------------

    if not proof_file.exists():

        print(
            "❌ proof.json отсутствует."
        )

        return None

    if not manifest_file.exists():

        print(
            "❌ manifest.sha256.json отсутствует."
        )

        return None

    proof = load_json(proof_file)
    manifest = load_json(manifest_file)

    if proof is None or manifest is None:

        print(
            "❌ Proof Package повреждён."
        )

        return None

    files = manifest.get(
        "files",
        {}
    )

    # --------------------------------------------------------
    # SHA-256 proof.json
    # --------------------------------------------------------

    expected_proof_hash = files.get(
        "proof.json"
    )

    if not expected_proof_hash:

        print(
            "❌ Manifest не содержит hash proof.json."
        )

        return None

    actual_proof_hash = sha256_file(
        proof_file
    )

    if actual_proof_hash != expected_proof_hash:

        print(
            "❌ INTEGRITY FAIL: proof.json"
        )

        print(
            f"Expected: {expected_proof_hash}"
        )

        print(
            f"Actual:   {actual_proof_hash}"
        )

        return None

    print(
        "proof.json:       ✓ SHA-256 PASS"
    )

    # --------------------------------------------------------
    # SHA-256 proof.md
    # --------------------------------------------------------

    expected_md_hash = files.get(
        "proof.md"
    )

    if expected_md_hash:

        if not proof_md_file.exists():

            print(
                "❌ INTEGRITY FAIL: proof.md отсутствует."
            )

            return None

        actual_md_hash = sha256_file(
            proof_md_file
        )

        if actual_md_hash != expected_md_hash:

            print(
                "❌ INTEGRITY FAIL: proof.md"
            )

            return None

        print(
            "proof.md:          ✓ SHA-256 PASS"
        )

    # --------------------------------------------------------
    # Semantic verification
    # --------------------------------------------------------

    validation = proof.get(
        "validation",
        {}
    )

    repeatability = proof.get(
        "repeatability",
        {}
    )

    economic = proof.get(
        "economic_value",
        {}
    )

    checks = {

        "evidence":
            validation.get("evidence") == "PASS",

        "repeatability":
            validation.get("repeatability") == "CONFIRMED"
            and bool(
                repeatability.get("confirmed")
            ),

        "canonical_case":
            validation.get("canonical_case")
            is not None,

        "roi":
            validation.get("roi") == "CALCULATED",

        "commercial_gate":
            validation.get("commercial_gate") == "PASS",

        "monthly_value":
            economic.get("monthly_kzt") is not None,

        "annual_value":
            economic.get("annual_kzt") is not None,
    }

    print()

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    if not all(checks.values()):

        print()
        print(
            "❌ Proof Package НЕ VERIFIED."
        )
        print(
            "Commercial Offer заблокирован."
        )

        return None

    print()
    print(
        "✓ PROOF PACKAGE VERIFIED"
    )

    return proof


# ============================================================
# OFFER BUILD
# ============================================================

def build_offer(proof):

    proof_id = proof["proof_id"]

    company = proof.get(
        "company",
        "Клиент"
    )

    process = proof.get(
        "process",
        "Процесс"
    )

    problem = proof.get(
        "problem",
        "Повышение эффективности процесса"
    )

    result = proof.get(
        "proven_result",
        {}
    )

    repeatability = proof.get(
        "repeatability",
        {}
    )

    economic = proof.get(
        "economic_value",
        {}
    )

    validation = proof.get(
        "validation",
        {}
    )

    before = float(
        result.get(
            "before_minutes",
            0
        )
    )

    after = float(
        result.get(
            "after_minutes",
            0
        )
    )

    improvement = float(
        result.get(
            "improvement_percent",
            0
        )
    )

    measurements = int(
        repeatability.get(
            "measurements",
            0
        )
    )

    monthly = float(
        economic.get(
            "monthly_kzt",
            0
        )
    )

    annual = float(
        economic.get(
            "annual_kzt",
            0
        )
    )

    canonical_case = validation.get(
        "canonical_case"
    )

    generated_at = datetime.now(
        timezone.utc
    ).isoformat()

    offer = {

        "offer_version": "1.1",

        "offer_id":
            f"offer_{proof_id}",

        "proof_id":
            proof_id,

        "audit_id":
            proof.get("audit_id"),

        "case_id":
            proof.get("case_id"),

        "company":
            company,

        "process":
            process,

        "source":
            "VERIFIED_PROOF_PACKAGE",

        "status":
            "READY",

        "generated_at":
            generated_at,

        "problem":
            problem,

        "validated_result": {

            "before_minutes":
                before,

            "after_minutes":
                after,

            "improvement_percent":
                improvement,
        },

        "evidence": {

            "measurements":
                measurements,

            "repeatability":
                "CONFIRMED",

            "canonical_case":
                canonical_case,
        },

        "economic_value": {

            "monthly_kzt":
                monthly,

            "annual_kzt":
                annual,
        },

        "commercial_position": {

            "value_basis":
                "validated_process improvement",

            "pricing_basis":
                "to be agreed with client",

            "source_of_claims":
                proof_id,
        },

        "commercial_claim":

            f"В процессе «{process}» "
            f"время выполнения сокращено "
            f"с {before:.1f} до {after:.1f} минут "
            f"({improvement:.2f}%) "
            f"по результатам "
            f"{measurements} независимых измерений.",

        "commercial_gate":
            "PASS",
    }

    return offer


# ============================================================
# MARKDOWN
# ============================================================

def render_markdown(offer):

    company = offer["company"]
    process = offer["process"]
    problem = offer["problem"]

    result = offer[
        "validated_result"
    ]

    evidence = offer[
        "evidence"
    ]

    economic = offer[
        "economic_value"
    ]

    return f"""# КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ

## A18.SYSTEMS

**Клиент:** {company}

**Процесс:** {process}

---

## 1. Задача

{problem}

---

## 2. Доказанный результат

В рамках валидированного процесса:

**{result["before_minutes"]:.1f} мин → {result["after_minutes"]:.1f} мин**

Снижение времени процесса:

**{result["improvement_percent"]:.2f}%**

Результат подтверждён:

- {evidence["measurements"]} независимыми измерениями
- повторяемость: **CONFIRMED**
- canonical case: **#{evidence["canonical_case"]}**

---

## 3. Экономический эффект

Расчётная экономическая ценность доказанного результата:

### {format_money(economic["monthly_kzt"])} ₸ / месяц

### {format_money(economic["annual_kzt"])} ₸ / год

Данные основаны исключительно на VERIFIED Proof Package:

`{offer["proof_id"]}`

---

## 4. Предлагаемое решение

A18.SYSTEMS предлагает перевести доказанный результат
в рабочий контур клиента с сохранением измеримости результата.

Работы могут включать:

1. настройку процесса;
2. автоматизацию сбора данных;
3. контроль выполнения;
4. формирование управленческого сигнала;
5. мониторинг результата;
6. повторную валидацию KPI после внедрения.

---

## 5. Ценность для клиента

Основная ценность проекта — не сама автоматизация,
а подтверждённое сокращение времени процесса.

Исходная база:

**{result["before_minutes"]:.1f} минут**

После внедрения:

**{result["after_minutes"]:.1f} минут**

Доказанное улучшение:

**{result["improvement_percent"]:.2f}%**

---

## 6. Экономическая база

Расчётная ценность:

**{format_money(economic["monthly_kzt"])} ₸ / месяц**

или

**{format_money(economic["annual_kzt"])} ₸ / год**

Стоимость проекта определяется отдельно
на основании согласованного объёма внедрения.

---

## 7. Основание предложения

Настоящее коммерческое предложение сформировано
автоматически из:

**VERIFIED COMMERCIAL PROOF PACKAGE**

Proof ID:

`{offer["proof_id"]}`

Commercial Gate:

**PASS**

Evidence:

**PASS**

ROI:

**CALCULATED**

---

## 8. Следующий шаг

Предлагается провести рабочую сессию,
зафиксировать целевой контур внедрения,
объём автоматизации и KPI,
после чего сформировать финальную стоимость проекта.

---

**A18.SYSTEMS**

*Evidence → Validation → Economic Value → Commercial Offer*
"""


# ============================================================
# BUILD
# ============================================================

def build(proof_id):

    print()
    print(
        "=== A18 COMMERCIAL OFFER ENGINE ==="
    )

    proof = load_verified_proof(
        proof_id
    )

    if proof is None:

        print()
        print(
            "COMMERCIAL OFFER: BLOCKED"
        )

        return 2

    offer = build_offer(
        proof
    )

    offer_dir = (
        OFFER_DIR
        / proof_id
    )

    offer_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    offer_json = (
        offer_dir
        / "offer.json"
    )

    offer_md = (
        offer_dir
        / "offer.md"
    )

    manifest = (
        offer_dir
        / "manifest.sha256.json"
    )

    # --------------------------------------------------------
    # Write offer
    # --------------------------------------------------------

    write_json(
        offer_json,
        offer
    )

    offer_md.write_text(
        render_markdown(offer),
        encoding="utf-8"
    )

    manifest_data = {

        "manifest_version":
            "1.0",

        "offer_id":
            offer["offer_id"],

        "proof_id":
            proof_id,

        "source":
            "VERIFIED_PROOF_PACKAGE",

        "generated_at":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "files": {

            "offer.json":
                sha256_file(
                    offer_json
                ),

            "offer.md":
                sha256_file(
                    offer_md
                ),
        }
    }

    write_json(
        manifest,
        manifest_data
    )

    # --------------------------------------------------------
    # Output
    # --------------------------------------------------------

    print()
    print(
        "=== A18 COMMERCIAL OFFER ==="
    )

    print()
    print(
        f"Offer ID:          {offer['offer_id']}"
    )

    print(
        f"Proof Package:     {proof_id}"
    )

    print(
        f"Company:           {offer['company']}"
    )

    print(
        f"Process:           {offer['process']}"
    )

    print(
        f"Improvement:       "
        f"{offer['validated_result']['improvement_percent']:.2f}%"
    )

    print(
        f"Monthly Value:     "
        f"{format_money(offer['economic_value']['monthly_kzt'])} ₸"
    )

    print(
        f"Annual Value:      "
        f"{format_money(offer['economic_value']['annual_kzt'])} ₸"
    )

    print(
        "Commercial Gate:   PASS"
    )

    print()
    print("FILES:")

    print(
        f"  {offer_json}"
    )

    print(
        f"  {offer_md}"
    )

    print(
        f"  {manifest}"
    )

    print()
    print(
        "COMMERCIAL OFFER: READY"
    )

    return 0


# ============================================================
# VERIFY OFFER
# ============================================================

def verify_offer(proof_id):

    offer_dir = (
        OFFER_DIR
        / proof_id
    )

    offer_json = (
        offer_dir
        / "offer.json"
    )

    offer_md = (
        offer_dir
        / "offer.md"
    )

    manifest = (
        offer_dir
        / "manifest.sha256.json"
    )

    print()
    print(
        "=== A18 COMMERCIAL OFFER VERIFY v1.2 ==="
    )

    # --------------------------------------------------------
    # 1. Offer files
    # --------------------------------------------------------

    if not offer_json.exists():

        print(
            "❌ offer.json не найден."
        )

        return 2

    if not offer_md.exists():

        print(
            "❌ offer.md не найден."
        )

        return 2

    if not manifest.exists():

        print(
            "❌ manifest.sha256.json не найден."
        )

        return 2

    manifest_data = load_json(
        manifest
    )

    if manifest_data is None:

        print(
            "❌ Offer manifest повреждён."
        )

        return 2

    files = manifest_data.get(
        "files",
        {}
    )

    # --------------------------------------------------------
    # 2. Offer integrity
    # --------------------------------------------------------

    integrity_checks = {

        "offer.json":
            sha256_file(
                offer_json
            ) == files.get(
                "offer.json"
            ),

        "offer.md":
            sha256_file(
                offer_md
            ) == files.get(
                "offer.md"
            ),
    }

    print()

    for name, result in integrity_checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"INTEGRITY_{name.upper()}"
        )

    if not all(
        integrity_checks.values()
    ):

        print()
        print(
            "❌ COMMERCIAL OFFER INTEGRITY FAILED"
        )

        print(
            "EXIT CODE           2"
        )

        return 2

    # --------------------------------------------------------
    # 3. Load offer
    # --------------------------------------------------------

    offer = load_json(
        offer_json
    )

    if offer is None:

        print(
            "❌ offer.json повреждён."
        )

        return 2

    # --------------------------------------------------------
    # 4. Offer semantic verification
    # --------------------------------------------------------

    semantic_checks = {

        "SOURCE_VERIFIED_PROOF":
            offer.get("source")
            == "VERIFIED_PROOF_PACKAGE",

        "COMMERCIAL_GATE":
            offer.get("commercial_gate")
            == "PASS",

        "STATUS_READY":
            offer.get("status")
            == "READY",

        "PROOF_ID":
            offer.get("proof_id")
            == proof_id,
    }

    print()

    for name, result in semantic_checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    if not all(
        semantic_checks.values()
    ):

        print()
        print(
            "❌ COMMERCIAL OFFER SEMANTIC VERIFY FAILED"
        )

        print(
            "EXIT CODE           2"
        )

        return 2

    # --------------------------------------------------------
    # 5. CRITICAL v1.2 GATE
    #
    # Re-verify the source Proof Package.
    #
    # Offer is NEVER trusted as an independent source.
    # --------------------------------------------------------

    print()
    print(
        "=== SOURCE PROOF RE-VERIFICATION ==="
    )

    source_proof = load_verified_proof(
        proof_id
    )

    if source_proof is None:

        print()
        print(
            "❌ SOURCE PROOF IS NO LONGER VERIFIED"
        )

        print(
            "Commercial Offer автоматически недействителен."
        )

        print(
            "EXIT CODE           2"
        )

        return 2

    # --------------------------------------------------------
    # 6. Cross-check immutable identity
    # --------------------------------------------------------

    source_checks = {

        "PROOF_ID":
            source_proof.get("proof_id")
            == offer.get("proof_id"),

        "AUDIT_ID":
            source_proof.get("audit_id")
            == offer.get("audit_id"),

        "CASE_ID":
            source_proof.get("case_id")
            == offer.get("case_id"),

        "COMPANY":
            source_proof.get("company")
            == offer.get("company"),

        "PROCESS":
            source_proof.get("process")
            == offer.get("process"),
    }

    print()
    print(
        "=== SOURCE ↔ OFFER IDENTITY ==="
    )

    for name, result in source_checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    if not all(
        source_checks.values()
    ):

        print()
        print(
            "❌ SOURCE / OFFER IDENTITY MISMATCH"
        )

        print(
            "EXIT CODE           2"
        )

        return 2

    # --------------------------------------------------------
    # 7. Cross-check commercial values
    #
    # Prevents manual modification of offer.json
    # followed by manifest regeneration.
    # --------------------------------------------------------

    source_result = source_proof.get(
        "proven_result",
        {}
    )

    offer_result = offer.get(
        "validated_result",
        {}
    )

    source_economic = source_proof.get(
        "economic_value",
        {}
    )

    offer_economic = offer.get(
        "economic_value",
        {}
    )

    value_checks = {

        "BEFORE_MINUTES":
            float(
                source_result.get(
                    "before_minutes"
                )
            )
            == float(
                offer_result.get(
                    "before_minutes"
                )
            ),

        "AFTER_MINUTES":
            float(
                source_result.get(
                    "after_minutes"
                )
            )
            == float(
                offer_result.get(
                    "after_minutes"
                )
            ),

        "IMPROVEMENT_PERCENT":
            float(
                source_result.get(
                    "improvement_percent"
                )
            )
            == float(
                offer_result.get(
                    "improvement_percent"
                )
            ),

        "MONTHLY_VALUE":
            float(
                source_economic.get(
                    "monthly_kzt"
                )
            )
            == float(
                offer_economic.get(
                    "monthly_kzt"
                )
            ),

        "ANNUAL_VALUE":
            float(
                source_economic.get(
                    "annual_kzt"
                )
            )
            == float(
                offer_economic.get(
                    "annual_kzt"
                )
            ),
    }

    print()
    print(
        "=== SOURCE ↔ OFFER VALUE CHECK ==="
    )

    for name, result in value_checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name}"
        )

    if not all(
        value_checks.values()
    ):

        print()
        print(
            "❌ SOURCE / OFFER VALUE MISMATCH"
        )

        print(
            "Commercial Offer автоматически заблокирован."
        )

        print(
            "EXIT CODE           2"
        )

        return 2

    # --------------------------------------------------------
    # FINAL GATE
    # --------------------------------------------------------

    print()
    print(
        "=========================================="
    )

    print(
        "COMMERCIAL OFFER VERIFIED"
    )

    print(
        "SOURCE PROOF VERIFIED"
    )

    print(
        "SOURCE ↔ OFFER CONSISTENCY VERIFIED"
    )

    print(
        "INTEGRITY VERIFIED"
    )

    print(
        "COMMERCIAL GATE       PASS"
    )

    print(
        "EXIT CODE           0"
    )

    print(
        "=========================================="
    )

    return 0


# ============================================================
# LIST
# ============================================================

def list_offers():

    print()
    print(
        "=== A18 COMMERCIAL OFFER REGISTRY ==="
    )
    print()

    if not OFFER_DIR.exists():

        print(
            "Offers: 0"
        )

        return 0

    found = False

    for directory in sorted(
        OFFER_DIR.iterdir()
    ):

        if not directory.is_dir():
            continue

        offer_file = (
            directory
            / "offer.json"
        )

        if not offer_file.exists():
            continue

        offer = load_json(
            offer_file
        )

        if not offer:
            continue

        found = True

        print(
            f"[{offer.get('offer_id')}] "
            f"{offer.get('company')} | "
            f"{offer.get('process')} | "
            f"PROOF {offer.get('proof_id')} | "
            f"READY"
        )

    if not found:

        print(
            "Offers: 0"
        )

    print()

    return 0


# ============================================================
# CLI
# ============================================================

def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Commercial Offer Engine v1.1

Commands:

  build <proof_id>
      создать коммерческое предложение
      ТОЛЬКО из VERIFIED Proof Package

  verify <proof_id>
      проверить целостность предложения

  list
      список коммерческих предложений

Examples:

  python3 modules/a18_market_validation/commercial_offer.py build audit_2_case_3

  python3 modules/a18_market_validation/commercial_offer.py verify audit_2_case_3

  python3 modules/a18_market_validation/commercial_offer.py list
"""
        )

        return 0

    command = sys.argv[1]

    if command == "build":

        if len(sys.argv) < 3:

            print(
                "❌ Укажите proof_id"
            )

            return 1

        return build(
            sys.argv[2]
        )

    if command == "verify":

        if len(sys.argv) < 3:

            print(
                "❌ Укажите proof_id"
            )

            return 1

        return verify_offer(
            sys.argv[2]
        )

    if command == "list":

        return list_offers()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":

    raise SystemExit(
        main()
    )
