#!/usr/bin/env python3
"""
A18 OS — Commercial Release Engine v1.0

Evidence
   ↓
Verified Proof
   ↓
Verified Offer
   ↓
Commercial Gate
   ↓
COMMERCIAL RELEASE

Release создаётся ТОЛЬКО если Commercial Gate = ALLOW.

Release является зафиксированным коммерческим пакетом кейса.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from modules.a18_market_validation.authority.release_writer import write_release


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

RELEASE_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "releases"
)

GATE_SCRIPT = (
    BASE_DIR
    / "modules"
    / "a18_market_validation"
    / "commercial_gate.py"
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


def write_json(path: Path, data):
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def copy_required(src_dir: Path, dst_dir: Path, filename: str):
    src = src_dir / filename
    dst = dst_dir / filename

    if not src.exists():
        raise RuntimeError(
            f"Required file missing: {src}"
        )

    shutil.copy2(src, dst)


# ============================================================
# GATE
# ============================================================

def run_gate(proof_id: str) -> bool:

    print()
    print("=== RUNNING COMMERCIAL GATE ===")

    result = subprocess.run(
        [
            sys.executable,
            str(GATE_SCRIPT),
            "check",
            proof_id,
        ],
        cwd=BASE_DIR,
    )

    if result.returncode != 0:
        print()
        print("❌ COMMERCIAL GATE BLOCKED")
        return False

    print()
    print("✓ COMMERCIAL GATE ALLOW")

    return True


# ============================================================
# RELEASE
# ============================================================

def next_release_id() -> str:

    RELEASE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    numbers = []

    for directory in RELEASE_DIR.iterdir():

        if not directory.is_dir():
            continue

        name = directory.name

        if name.startswith("release_"):
            try:
                numbers.append(
                    int(name.replace("release_", ""))
                )
            except ValueError:
                pass

    number = max(numbers, default=0) + 1

    return f"release_{number:04d}"


def build_release(proof_id: str):

    proof_dir = PROOF_DIR / proof_id
    offer_dir = OFFER_DIR / proof_id

    proof_file = proof_dir / "proof.json"
    offer_file = offer_dir / "offer.json"

    if not proof_file.exists():
        raise RuntimeError(
            "proof.json отсутствует"
        )

    if not offer_file.exists():
        raise RuntimeError(
            "offer.json отсутствует"
        )

    proof = load_json(proof_file)
    offer = load_json(offer_file)

    if proof is None:
        raise RuntimeError(
            "proof.json повреждён"
        )

    if offer is None:
        raise RuntimeError(
            "offer.json повреждён"
        )

    release_id = next_release_id()

    release_dir = RELEASE_DIR / release_id

    release_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    # --------------------------------------------------------
    # Copy verified proof
    # --------------------------------------------------------

    proof_release = release_dir / "proof"
    offer_release = release_dir / "offer"

    proof_release.mkdir()
    offer_release.mkdir()

    for filename in (
        "proof.json",
        "proof.md",
        "manifest.sha256.json",
    ):
        copy_required(
            proof_dir,
            proof_release,
            filename,
        )

    # --------------------------------------------------------
    # Copy verified offer
    # --------------------------------------------------------

    for filename in (
        "offer.json",
        "offer.md",
        "manifest.sha256.json",
    ):
        copy_required(
            offer_dir,
            offer_release,
            filename,
        )

    # --------------------------------------------------------
    # Commercial decision
    # --------------------------------------------------------

    gate = {
        "gate_version": "1.0",
        "proof_id": proof_id,
        "decision": "ALLOW",
        "status": "APPROVED",
        "verified": True,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    write_json(
        release_dir / "commercial_gate.json",
        gate,
    )

    # --------------------------------------------------------
    # Release metadata
    # --------------------------------------------------------

    release = {
        "release_version": "1.0",

        "release_id": release_id,

        "status": "APPROVED",

        "proof_id": proof_id,

        "offer_id":
            offer.get("offer_id"),

        "company":
            offer.get("company"),

        "process":
            offer.get("process"),

        "source":
            "VERIFIED_COMMERCIAL_PIPELINE",

        "commercial_decision":
            "ALLOW",

        "validated_result":
            offer.get(
                "validated_result",
                {},
            ),

        "economic_value":
            offer.get(
                "economic_value",
                {},
            ),

        "artifacts": {
            "proof":
                "proof/",
            "offer":
                "offer/",
            "commercial_gate":
                "commercial_gate.json",
        },

        "generated_at":
            datetime.now(
                timezone.utc
            ).isoformat(),
    }

    write_release(release)

    # --------------------------------------------------------
    # Release manifest
    # --------------------------------------------------------

    files = {}

    for path in sorted(
        release_dir.rglob("*")
    ):

        if not path.is_file():
            continue

        relative = path.relative_to(
            release_dir
        ).as_posix()

        if relative == "release_manifest.sha256.json":
            continue

        files[relative] = sha256_file(path)

    manifest = {
        "manifest_version": "1.0",

        "release_id":
            release_id,

        "proof_id":
            proof_id,

        "status":
            "APPROVED",

        "commercial_decision":
            "ALLOW",

        "files":
            files,

        "generated_at":
            datetime.now(
                timezone.utc
            ).isoformat(),
    }

    write_json(
        release_dir
        / "release_manifest.sha256.json",
        manifest,
    )

    return release_id, release_dir, release


# ============================================================
# VERIFY RELEASE
# ============================================================

def verify_release(release_id: str):

    release_dir = (
        RELEASE_DIR
        / release_id
    )

    manifest_file = (
        release_dir
        / "release_manifest.sha256.json"
    )

    release_file = (
        release_dir
        / "release.json"
    )

    gate_file = (
        release_dir
        / "commercial_gate.json"
    )

    print()
    print("=== A18 COMMERCIAL RELEASE VERIFY ===")
    print()
    print(f"Release ID: {release_id}")

    if not release_dir.exists():
        print("❌ Release отсутствует")
        return 2

    manifest = load_json(
        manifest_file
    )

    release = load_json(
        release_file
    )

    gate = load_json(
        gate_file
    )

    if not manifest:
        print("❌ Release manifest повреждён")
        return 2

    if not release:
        print("❌ release.json повреждён")
        return 2

    if not gate:
        print("❌ commercial_gate.json повреждён")
        return 2

    files = manifest.get(
        "files",
        {},
    )

    integrity_ok = True

    print()
    print("=== INTEGRITY ===")

    for relative, expected in files.items():

        path = release_dir / relative

        ok = (
            path.exists()
            and sha256_file(path) == expected
        )

        print(
            f"{'✓' if ok else '✗'} "
            f"{relative}"
        )

        if not ok:
            integrity_ok = False

    semantic_checks = {

        "STATUS_APPROVED":
            release.get("status")
            == "APPROVED",

        "DECISION_ALLOW":
            release.get("commercial_decision")
            == "ALLOW",

        "SOURCE_PIPELINE":
            release.get("source")
            == "VERIFIED_COMMERCIAL_PIPELINE",

        "GATE_APPROVED":
            gate.get("decision")
            == "ALLOW",

        "GATE_VERIFIED":
            gate.get("verified")
            is True,

        "PROOF_ID":
            release.get("proof_id")
            == gate.get("proof_id"),

    }

    print()
    print("=== SEMANTIC ===")

    for name, ok in semantic_checks.items():

        print(
            f"{'✓' if ok else '✗'} "
            f"{name}"
        )

    all_ok = (
        integrity_ok
        and all(
            semantic_checks.values()
        )
    )

    print()

    if all_ok:

        print(
            "COMMERCIAL RELEASE VERIFIED"
        )

        print(
            "STATUS: APPROVED"
        )

        print(
            "EXIT CODE 0"
        )

        return 0

    print(
        "COMMERCIAL RELEASE VERIFY FAILED"
    )

    print(
        "EXIT CODE 2"
    )

    return 2


# ============================================================
# RELEASE COMMAND
# ============================================================

def release(proof_id: str):

    print()
    print("======================================")
    print("A18 COMMERCIAL RELEASE")
    print("======================================")

    print()
    print(f"Proof ID: {proof_id}")

    # --------------------------------------------------------
    # Gate MUST pass
    # --------------------------------------------------------

    if not run_gate(proof_id):
        return 2

    # --------------------------------------------------------
    # Build immutable release package
    # --------------------------------------------------------

    try:

        release_id, release_dir, data = (
            build_release(proof_id)
        )

    except Exception as exc:

        print()
        print(
            f"❌ RELEASE BUILD FAILED: {exc}"
        )

        return 2

    print()
    print("=== RELEASE APPROVED ===")

    print()
    print(
        f"Release ID:       {release_id}"
    )

    print(
        f"Company:          {data['company']}"
    )

    print(
        f"Process:          {data['process']}"
    )

    result = data.get(
        "validated_result",
        {},
    )

    economic = data.get(
        "economic_value",
        {},
    )

    print(
        f"Improvement:      "
        f"{result.get('improvement_percent')}%"
    )

    print(
        f"Monthly Value:    "
        f"{economic.get('monthly_kzt')} ₸"
    )

    print(
        f"Annual Value:     "
        f"{economic.get('annual_kzt')} ₸"
    )

    print()
    print(
        f"Release Directory:"
    )

    print(
        f"  {release_dir}"
    )

    print()
    print(
        "STATUS: APPROVED"
    )

    print(
        "COMMERCIAL RELEASE: READY"
    )

    return 0


# ============================================================
# LIST
# ============================================================

def list_releases():

    print()
    print(
        "=== A18 COMMERCIAL RELEASE REGISTRY ==="
    )
    print()

    if not RELEASE_DIR.exists():

        print("Releases: 0")
        return 0

    found = False

    for directory in sorted(
        RELEASE_DIR.iterdir()
    ):

        if not directory.is_dir():
            continue

        release_file = (
            directory
            / "release.json"
        )

        if not release_file.exists():
            continue

        data = load_json(
            release_file
        )

        if not data:
            continue

        found = True

        print(
            f"[{data.get('release_id')}] "
            f"{data.get('company')} | "
            f"{data.get('process')} | "
            f"PROOF {data.get('proof_id')} | "
            f"{data.get('status')}"
        )

    if not found:
        print("Releases: 0")

    print()

    return 0


# ============================================================
# CLI
# ============================================================

def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Commercial Release Engine v1.0

Commands:

  release <proof_id>
      создать APPROVED commercial release

  verify <release_id>
      проверить release целиком

  list
      список commercial releases

Examples:

  python3 modules/a18_market_validation/commercial_release.py release audit_2_case_3

  python3 modules/a18_market_validation/commercial_release.py verify release_0001

  python3 modules/a18_market_validation/commercial_release.py list
"""
        )

        return 0

    command = sys.argv[1]

    if command == "release":

        if len(sys.argv) < 3:
            print("❌ Укажите proof_id")
            return 1

        return release(
            sys.argv[2]
        )

    if command == "verify":

        if len(sys.argv) < 3:
            print("❌ Укажите release_id")
            return 1

        return verify_release(
            sys.argv[2]
        )

    if command == "list":
        return list_releases()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
