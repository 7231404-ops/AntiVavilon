#!/usr/bin/env python3
"""
A18 OS — Commercial Gate v1.0

Последний контроль перед коммерческой продажей.

Pipeline:

    EVIDENCE
       ↓
    VERIFIED PROOF
       ↓
    VERIFIED OFFER
       ↓
    COMMERCIAL GATE
       ↓
    ALLOW / BLOCK

ВАЖНО:
Commercial Gate НЕ читает pilots.json, case_studies.json
или roi_models.json.

Источник данных:
    proof.json
    proof manifest
    offer.json
    offer manifest
"""

from __future__ import annotations

import hashlib
import json
import sys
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
            path.read_text(encoding="utf-8")
        )
    except Exception:
        return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def check_hash(
    path: Path,
    expected: str | None,
) -> bool:

    if not path.exists():
        return False

    if not expected:
        return False

    return sha256_file(path) == expected


# ============================================================
# PROOF VERIFICATION
# ============================================================

def verify_proof(proof_id: str):

    directory = PROOF_DIR / proof_id

    proof_file = directory / "proof.json"
    proof_md = directory / "proof.md"
    manifest_file = directory / "manifest.sha256.json"

    if not proof_file.exists():
        return False, "proof.json отсутствует"

    if not manifest_file.exists():
        return False, "manifest.sha256.json отсутствует"

    proof = load_json(proof_file)
    manifest = load_json(manifest_file)

    if proof is None:
        return False, "proof.json повреждён"

    if manifest is None:
        return False, "manifest повреждён"

    files = manifest.get("files", {})

    if not check_hash(
        proof_file,
        files.get("proof.json"),
    ):
        return False, "SHA-256 proof.json FAIL"

    expected_md = files.get("proof.md")

    if expected_md:

        if not check_hash(
            proof_md,
            expected_md,
        ):
            return False, "SHA-256 proof.md FAIL"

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

    if validation.get("evidence") != "PASS":
        return False, "Evidence != PASS"

    if validation.get("repeatability") != "CONFIRMED":
        return False, "Validation repeatability != CONFIRMED"

    if not repeatability.get("confirmed"):
        return False, "Repeatability flag != true"

    if validation.get("canonical_case") is None:
        return False, "canonical_case отсутствует"

    if validation.get("roi") != "CALCULATED":
        return False, "ROI != CALCULATED"

    if validation.get("commercial_gate") != "PASS":
        return False, "Proof commercial_gate != PASS"

    if economic.get("monthly_kzt") is None:
        return False, "monthly_kzt отсутствует"

    if economic.get("annual_kzt") is None:
        return False, "annual_kzt отсутствует"

    return True, proof


# ============================================================
# OFFER VERIFICATION
# ============================================================

def verify_offer(proof_id: str):

    directory = OFFER_DIR / proof_id

    offer_file = directory / "offer.json"
    offer_md = directory / "offer.md"
    manifest_file = directory / "manifest.sha256.json"

    if not offer_file.exists():
        return False, "offer.json отсутствует"

    if not offer_md.exists():
        return False, "offer.md отсутствует"

    if not manifest_file.exists():
        return False, "offer manifest отсутствует"

    offer = load_json(offer_file)
    manifest = load_json(manifest_file)

    if offer is None:
        return False, "offer.json повреждён"

    if manifest is None:
        return False, "offer manifest повреждён"

    files = manifest.get("files", {})

    if not check_hash(
        offer_file,
        files.get("offer.json"),
    ):
        return False, "SHA-256 offer.json FAIL"

    if not check_hash(
        offer_md,
        files.get("offer.md"),
    ):
        return False, "SHA-256 offer.md FAIL"

    if offer.get("source") != "VERIFIED_PROOF_PACKAGE":
        return False, "Offer source не VERIFIED_PROOF_PACKAGE"

    if offer.get("status") != "READY":
        return False, "Offer status != READY"

    if offer.get("commercial_gate") != "PASS":
        return False, "Offer commercial_gate != PASS"

    if offer.get("proof_id") != proof_id:
        return False, "Offer proof_id mismatch"

    return True, offer


# ============================================================
# CONSISTENCY CHECK
# ============================================================

def consistency_check(proof, offer):

    checks = {
        "proof_id":
            proof.get("proof_id")
            == offer.get("proof_id"),

        "audit_id":
            proof.get("audit_id")
            == offer.get("audit_id"),

        "case_id":
            proof.get("case_id")
            == offer.get("case_id"),

        "company":
            proof.get("company")
            == offer.get("company"),

        "process":
            proof.get("process")
            == offer.get("process"),
    }

    proof_result = proof.get(
        "proven_result",
        {}
    )

    offer_result = offer.get(
        "validated_result",
        {}
    )

    checks.update({

        "before_minutes":
            float(
                proof_result.get(
                    "before_minutes",
                    -1
                )
            )
            ==
            float(
                offer_result.get(
                    "before_minutes",
                    -2
                )
            ),

        "after_minutes":
            float(
                proof_result.get(
                    "after_minutes",
                    -1
                )
            )
            ==
            float(
                offer_result.get(
                    "after_minutes",
                    -2
                )
            ),

        "improvement_percent":
            abs(
                float(
                    proof_result.get(
                        "improvement_percent",
                        -1
                    )
                )
                -
                float(
                    offer_result.get(
                        "improvement_percent",
                        -2
                    )
                )
            ) < 0.000001,
    })

    proof_economic = proof.get(
        "economic_value",
        {}
    )

    offer_economic = offer.get(
        "economic_value",
        {}
    )

    checks.update({

        "monthly_kzt":
            float(
                proof_economic.get(
                    "monthly_kzt",
                    -1
                )
            )
            ==
            float(
                offer_economic.get(
                    "monthly_kzt",
                    -2
                )
            ),

        "annual_kzt":
            float(
                proof_economic.get(
                    "annual_kzt",
                    -1
                )
            )
            ==
            float(
                offer_economic.get(
                    "annual_kzt",
                    -2
                )
            ),
    })

    return checks


# ============================================================
# COMMERCIAL GATE
# ============================================================

def check(proof_id: str):

    print()
    print("=== A18 COMMERCIAL GATE ===")
    print()
    print(f"Proof ID: {proof_id}")
    print()

    # --------------------------------------------------------
    # 1. PROOF
    # --------------------------------------------------------

    proof_ok, proof_result = verify_proof(
        proof_id
    )

    print(
        f"{'✓' if proof_ok else '✗'} "
        f"PROOF"
    )

    if not proof_ok:
        print()
        print(
            f"Reason: {proof_result}"
        )
        print()
        print(
            "COMMERCIAL DECISION: BLOCK"
        )
        print(
            "EXIT CODE 2"
        )
        return 2

    proof = proof_result

    # --------------------------------------------------------
    # 2. OFFER
    # --------------------------------------------------------

    offer_ok, offer_result = verify_offer(
        proof_id
    )

    print(
        f"{'✓' if offer_ok else '✗'} "
        f"OFFER"
    )

    if not offer_ok:
        print()
        print(
            f"Reason: {offer_result}"
        )
        print()
        print(
            "COMMERCIAL DECISION: BLOCK"
        )
        print(
            "EXIT CODE 2"
        )
        return 2

    offer = offer_result

    # --------------------------------------------------------
    # 3. CONSISTENCY
    # --------------------------------------------------------

    checks = consistency_check(
        proof,
        offer
    )

    print()
    print("=== CONSISTENCY ===")

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    consistency_ok = all(
        checks.values()
    )

    # --------------------------------------------------------
    # 4. FINAL DECISION
    # --------------------------------------------------------

    print()
    print("=== FINAL COMMERCIAL GATE ===")
    print()

    print(
        f"{'✓' if proof_ok else '✗'} "
        "PROOF VERIFIED"
    )

    print(
        f"{'✓' if offer_ok else '✗'} "
        "OFFER VERIFIED"
    )

    print(
        f"{'✓' if consistency_ok else '✗'} "
        "CONSISTENCY"
    )

    print()

    if not consistency_ok:

        print(
            "COMMERCIAL DECISION: BLOCK"
        )

        print(
            "EXIT CODE 2"
        )

        return 2

    print(
        "COMMERCIAL DECISION: ALLOW"
    )

    print()
    print(
        "✓ VERIFIED EVIDENCE"
    )

    print(
        "✓ VERIFIED PROOF"
    )

    print(
        "✓ VERIFIED OFFER"
    )

    print(
        "✓ DATA CONSISTENCY"
    )

    print()
    print(
        "COMMERCIAL GATE: PASS"
    )

    print(
        "EXIT CODE 0"
    )

    return 0


# ============================================================
# CLI
# ============================================================

def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Commercial Gate v1.0

Commands:

  check <proof_id>
      проверить готовность кейса к коммерческой продаже

Example:

  python3 modules/a18_market_validation/commercial_gate.py check audit_2_case_3
"""
        )

        return 0

    command = sys.argv[1]

    if command == "check":

        if len(sys.argv) < 3:

            print(
                "❌ Укажите proof_id"
            )

            return 1

        return check(
            sys.argv[2]
        )

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
