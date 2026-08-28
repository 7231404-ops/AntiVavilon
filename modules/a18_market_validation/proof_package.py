#!/usr/bin/env python3

"""
A18 OS — Commercial Proof Package v1.1

Создаёт проверяемый snapshot коммерческого доказательства.

Контур:

Audit
  ↓
Pilots
  ↓
Evidence
  ↓
Repeatability
  ↓
Canonical Case
  ↓
ROI
  ↓
Commercial Proof Package
  ↓
SHA-256 Integrity
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "market_validation"

CASES_FILE = DATA_DIR / "case_studies.json"
PILOTS_FILE = DATA_DIR / "pilots.json"
ROI_FILE = DATA_DIR / "roi_models.json"

PROOF_DIR = DATA_DIR / "proof"


def load(path):
    if not path.exists():
        return []

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def sha256_file(path):
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return h.hexdigest()


def get_canonical_case(audit_id):

    cases = load(CASES_FILE)

    candidates = [
        c for c in cases
        if c.get("audit_id") == audit_id
        and c.get("status") == "validated"
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda c: (
            bool(c.get("canonical")),
            bool(c.get("repeatability")),
            c.get("measurements", 0),
            c.get("id", 0),
        ),
    )


def get_pilots(audit_id):

    pilots = load(PILOTS_FILE)

    return [
        p for p in pilots
        if p.get("audit_id") == audit_id
        and p.get("status") == "done"
        and p.get("baseline_minutes") is not None
        and p.get("after_minutes") is not None
    ]


def get_roi(case_id):

    rois = load(ROI_FILE)

    candidates = [
        r for r in rois
        if r.get("case_id") == case_id
        and r.get("status") == "calculated"
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda r: r.get("id", 0)
    )


def build_package(audit_id):

    case = get_canonical_case(audit_id)

    if not case:
        print("❌ Canonical Case не найден.")
        return 1

    pilots = get_pilots(audit_id)

    if len(pilots) < 2:
        print("❌ Недостаточно завершённых измерений.")
        return 1

    roi = get_roi(case.get("id"))

    if not roi:
        print("❌ ROI для Canonical Case не найден.")
        return 1

    if not case.get("repeatability"):
        print("❌ Repeatability не подтверждена.")
        return 1

    proof_id = (
        f"audit_{audit_id}"
        f"_case_{case.get('id')}"
    )

    out_dir = PROOF_DIR / proof_id
    out_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    generated_at = datetime.now(
        timezone.utc
    ).isoformat()

    package = {
        "proof_version": "1.1",
        "proof_id": proof_id,
        "generated_at": generated_at,

        "audit_id": audit_id,
        "case_id": case.get("id"),

        "company": case.get("company"),
        "process": case.get("process"),
        "problem": case.get("problem"),

        "proven_result": {
            "before_minutes": float(
                case.get("before_minutes", 0)
            ),
            "after_minutes": float(
                case.get("after_minutes", 0)
            ),
            "improvement_percent": float(
                case.get("improvement_percent", 0)
            ),
        },

        "repeatability": {
            "measurements": len(pilots),
            "confirmed": bool(
                case.get("repeatability")
            ),
        },

        "pilots": [
            {
                "pilot_id": p.get("id"),
                "before_minutes": p.get(
                    "baseline_minutes"
                ),
                "after_minutes": p.get(
                    "after_minutes"
                ),
                "improvement_percent": p.get(
                    "improvement_percent"
                ),
            }
            for p in pilots
        ],

        "economic_value": {
            "frequency_month": roi.get(
                "frequency_month"
            ),
            "hourly_rate": roi.get(
                "hourly_rate"
            ),
            "saved_minutes_per_event": roi.get(
                "saved_minutes_per_event"
            ),
            "saved_hours_month": roi.get(
                "saved_hours_month"
            ),
            "monthly_kzt": float(
                roi.get("monthly_value", 0)
            ),
            "annual_kzt": float(
                roi.get("annual_value", 0)
            ),
        },

        "validation": {
            "evidence": "PASS",
            "repeatability": "CONFIRMED",
            "canonical_case": case.get("id"),
            "roi": "CALCULATED",
            "commercial_gate": "PASS",
        },
    }

    json_path = out_dir / "proof.json"

    json_path.write_text(
        json.dumps(
            package,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    md = f"""# A18 Commercial Proof Package

## Client

**{case.get("company")}**

## Process

**{case.get("process")}**

## Problem

{case.get("problem")}

## Proven Result

**{float(case.get("before_minutes")):.1f} min → {float(case.get("after_minutes")):.1f} min**

Improvement: **{float(case.get("improvement_percent")):.2f}%**

## Repeatability

Measurements: **{len(pilots)}**

Status: **CONFIRMED**

## Pilot Measurements

"""

    for p in pilots:
        md += (
            f"- Pilot #{p.get('id')}: "
            f"{float(p.get('baseline_minutes')):.1f} → "
            f"{float(p.get('after_minutes')):.1f} min "
            f"({float(p.get('improvement_percent')):.2f}%)\n"
        )

    md += f"""
## Economic Value

- Frequency: **{roi.get("frequency_month")} events/month**
- Hourly rate: **{float(roi.get("hourly_rate")):,.0f} ₸**
- Saved time/event: **{float(roi.get("saved_minutes_per_event")):.1f} min**
- Saved time/month: **{float(roi.get("saved_hours_month")):.1f} h**
- Monthly effect: **{float(roi.get("monthly_value")):,.0f} ₸**
- Annual effect: **{float(roi.get("annual_value")):,.0f} ₸**

## Validation

| Check | Status |
|---|---|
| Evidence | PASS |
| Repeatability | CONFIRMED |
| Canonical Case | #{case.get("id")} |
| ROI | CALCULATED |
| Commercial Gate | PASS |

## Proof Status

**COMMERCIAL PROOF VERIFIED**

Generated: `{generated_at}`

Proof ID: `{proof_id}`
"""

    md_path = out_dir / "proof.md"

    md_path.write_text(
        md,
        encoding="utf-8"
    )

    manifest = {
        "proof_id": proof_id,
        "proof_version": "1.1",
        "generated_at": generated_at,
        "files": {
            "proof.json": sha256_file(json_path),
            "proof.md": sha256_file(md_path),
        },
    }

    manifest_path = out_dir / "manifest.sha256.json"

    manifest_path.write_text(
        json.dumps(
            manifest,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    print()
    print("=== A18 COMMERCIAL PROOF PACKAGE ===")
    print()
    print(f"Proof ID:          {proof_id}")
    print(f"Company:           {case.get('company')}")
    print(f"Process:           {case.get('process')}")
    print(f"Canonical Case:    #{case.get('id')}")
    print(
        f"Improvement:       "
        f"{float(case.get('improvement_percent')):.2f}%"
    )
    print(
        f"Monthly Value:     "
        f"{float(roi.get('monthly_value')):,.0f} ₸"
    )
    print(
        f"Annual Value:      "
        f"{float(roi.get('annual_value')):,.0f} ₸"
    )
    print("Evidence:          PASS")
    print("Repeatability:     CONFIRMED")
    print("Commercial Gate:   PASS")
    print()
    print("FILES:")
    print(f"  {json_path}")
    print(f"  {md_path}")
    print(f"  {manifest_path}")
    print()
    print("INTEGRITY:         SHA-256 CREATED")
    print()

    return 0


def verify(audit_id):

    case = get_canonical_case(audit_id)

    if not case:
        print("❌ Canonical Case не найден.")
        return 1

    proof_id = (
        f"audit_{audit_id}"
        f"_case_{case.get('id')}"
    )

    out_dir = PROOF_DIR / proof_id

    json_path = out_dir / "proof.json"
    md_path = out_dir / "proof.md"
    manifest_path = out_dir / "manifest.sha256.json"

    print()
    print("=== A18 COMMERCIAL PROOF VERIFY ===")
    print()
    print(f"Proof ID:          {proof_id}")

    if not (
        json_path.exists()
        and md_path.exists()
        and manifest_path.exists()
    ):
        print("❌ Snapshot incomplete.")
        return 2

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    expected_json = manifest["files"]["proof.json"]
    expected_md = manifest["files"]["proof.md"]

    actual_json = sha256_file(json_path)
    actual_md = sha256_file(md_path)

    json_ok = actual_json == expected_json
    md_ok = actual_md == expected_md

    print(
        f"proof.json:       "
        f"{'✓ PASS' if json_ok else '✗ FAIL'}"
    )

    print(
        f"proof.md:         "
        f"{'✓ PASS' if md_ok else '✗ FAIL'}"
    )

    package = json.loads(
        json_path.read_text(
            encoding="utf-8"
        )
    )

    checks = {
        "evidence": (
            package.get("validation", {})
            .get("evidence") == "PASS"
        ),
        "repeatability": (
            package.get("validation", {})
            .get("repeatability") == "CONFIRMED"
        ),
        "canonical_case": (
            package.get("validation", {})
            .get("canonical_case")
            == case.get("id")
        ),
        "roi": (
            package.get("validation", {})
            .get("roi") == "CALCULATED"
        ),
        "commercial_gate": (
            package.get("validation", {})
            .get("commercial_gate") == "PASS"
        ),
        "integrity": json_ok and md_ok,
    }

    print()

    for name, result in checks.items():
        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    verified = all(checks.values())

    print()

    if verified:
        print("COMMERCIAL PROOF   VERIFIED")
        print("EXIT CODE           0")
        return 0

    print("COMMERCIAL PROOF   FAILED")
    print("EXIT CODE           2")
    return 2


def list_packages():

    if not PROOF_DIR.exists():
        print("No proof packages.")
        return 0

    print()
    print("=== A18 PROOF PACKAGE REGISTRY ===")
    print()

    found = False

    for directory in sorted(PROOF_DIR.iterdir()):

        if not directory.is_dir():
            continue

        proof_file = directory / "proof.json"

        if not proof_file.exists():
            continue

        found = True

        package = json.loads(
            proof_file.read_text(
                encoding="utf-8"
            )
        )

        print(
            f"[{package.get('proof_id')}] "
            f"{package.get('company')} | "
            f"{package.get('process')} | "
            f"CASE #{package.get('case_id')} | "
            f"COMMERCIAL PASS"
        )

    if not found:
        print("Proof packages: 0")

    print()

    return 0


def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Commercial Proof Package v1.1

Commands:

  build <audit_id>
      создать Proof Package

  verify <audit_id>
      проверить целостность snapshot

  list
      список Proof Packages

Examples:

  python3 modules/a18_market_validation/proof_package.py build 2

  python3 modules/a18_market_validation/proof_package.py verify 2

  python3 modules/a18_market_validation/proof_package.py list
"""
        )

        return 0

    command = sys.argv[1]

    if command == "build":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id")
            return 1

        return build_package(
            int(sys.argv[2])
        )

    if command == "verify":

        if len(sys.argv) < 3:
            print("❌ Укажите audit_id")
            return 1

        return verify(
            int(sys.argv[2])
        )

    if command == "list":
        return list_packages()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
