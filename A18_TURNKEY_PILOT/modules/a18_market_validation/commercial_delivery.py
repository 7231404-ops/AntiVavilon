#!/usr/bin/env python3
"""
A18 OS — Commercial Delivery Engine v1.0

Назначение:

    APPROVED RELEASE
          ↓
    DELIVERY PACKAGE
          ↓
    SENT / NEGOTIATION / WON / LOST / DELIVERED

ВАЖНО:

1. Proof НЕ изменяется.
2. Offer НЕ изменяется.
3. Release НЕ изменяется.
4. Delivery только ссылается на APPROVED Release.
5. Все действия фиксируются в delivery.json.
6. Каждая версия delivery имеет SHA-256 manifest.

SOURCE OF TRUTH:

    data/market_validation/releases/<release_id>/

Delivery registry:

    data/market_validation/deliveries/<release_id>/
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

RELEASE_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "releases"
)

DELIVERY_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "deliveries"
)


# ============================================================
# UTILS
# ============================================================

def now():
    return datetime.now(timezone.utc).isoformat()


def load_json(path: Path):
    if not path.exists():
        return None

    try:
        return json.loads(
            path.read_text(encoding="utf-8")
        )
    except Exception as exc:
        print(f"❌ JSON ERROR: {path}: {exc}")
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


def sha256_file(path: Path):
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


# ============================================================
# RELEASE
# ============================================================

def find_release(release_id: str):
    directory = RELEASE_DIR / release_id

    if not directory.exists():
        return None, f"Release directory отсутствует: {directory}"

    release_file = directory / "release.json"

    if not release_file.exists():
        return None, "release.json отсутствует"

    release = load_json(release_file)

    if release is None:
        return None, "release.json повреждён"

    return release, None


def verify_release(release_id: str):

    print()
    print("=== A18 APPROVED RELEASE CHECK ===")
    print()
    print(f"Release ID: {release_id}")

    release, error = find_release(release_id)

    if release is None:
        print(f"❌ {error}")
        return False, None

    checks = {
        "release_id":
            release.get("release_id") == release_id,

        "status":
            release.get("status") == "APPROVED",

        "proof_id":
            bool(release.get("proof_id")),

        "company":
            bool(release.get("company")),

        "process":
            bool(release.get("process")),
    }

    for name, result in checks.items():
        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    if not all(checks.values()):
        print()
        print("❌ RELEASE NOT APPROVED")
        return False, None

    print()
    print("✓ APPROVED RELEASE VERIFIED")

    return True, release


# ============================================================
# DELIVERY
# ============================================================

def build_delivery(release_id: str, release: dict):

    delivery_directory = (
        DELIVERY_DIR
        / release_id
    )

    delivery_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    delivery_file = (
        delivery_directory
        / "delivery.json"
    )

    existing = load_json(delivery_file)

    if existing:
        return existing

    delivery = {
        "delivery_version": "1.0",

        "delivery_id":
            f"delivery_{release_id}",

        "release_id":
            release_id,

        "proof_id":
            release.get("proof_id"),

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        "status":
            "READY_TO_SEND",

        "created_at":
            now(),

        "updated_at":
            now(),

        "commercial_value": {
            "improvement_percent":
                release.get(
                    "validated_result",
                    {}
                ).get(
                    "improvement_percent"
                ),

            "monthly_kzt":
                release.get(
                    "economic_value",
                    {}
                ).get(
                    "monthly_kzt"
                ),

            "annual_kzt":
                release.get(
                    "economic_value",
                    {}
                ).get(
                    "annual_kzt"
                ),
        },

        "source":
            "APPROVED_COMMERCIAL_RELEASE",

        "immutable_source":
            True,

        "events": [
            {
                "event":
                    "DELIVERY_CREATED",

                "timestamp":
                    now(),

                "release_id":
                    release_id,
            }
        ],
    }

    write_json(
        delivery_file,
        delivery,
    )

    return delivery


# ============================================================
# MARKDOWN
# ============================================================

def write_delivery_markdown(
    directory: Path,
    delivery: dict,
):

    value = delivery.get(
        "commercial_value",
        {}
    )

    text = f"""# A18 COMMERCIAL DELIVERY

## Client

**{delivery.get("company")}**

## Process

**{delivery.get("process")}**

## Delivery

`{delivery.get("delivery_id")}`

## Release

`{delivery.get("release_id")}`

## Proof

`{delivery.get("proof_id")}`

---

## Validated Commercial Value

Improvement:

**{value.get("improvement_percent")}%**

Monthly value:

**{value.get("monthly_kzt")} ₸**

Annual value:

**{value.get("annual_kzt")} ₸**

---

## Status

**{delivery.get("status")}**

---

SOURCE:

`APPROVED_COMMERCIAL_RELEASE`

A18.SYSTEMS

Evidence → Proof → Offer → Gate → Release → Delivery
"""

    (directory / "delivery.md").write_text(
        text,
        encoding="utf-8",
    )



# ============================================================
# MANIFEST
# ============================================================

def build_manifest(
    delivery_directory: Path,
    delivery: dict,
):

    files = {}

    for path in sorted(
        delivery_directory.iterdir()
    ):
        if not path.is_file():
            continue

        if path.name == "manifest.sha256.json":
            continue

        files[path.name] = sha256_file(path)

    manifest = {
        "manifest_version":
            "1.0",

        "delivery_id":
            delivery["delivery_id"],

        "release_id":
            delivery["release_id"],

        "proof_id":
            delivery["proof_id"],

        "generated_at":
            now(),

        "files":
            files,
    }

    write_json(
        delivery_directory
        / "manifest.sha256.json",
        manifest,
    )


# ============================================================
# STATUS
# ============================================================

ALLOWED_STATUSES = {
    "READY_TO_SEND",
    "SENT",
    "NEGOTIATION",
    "WON",
    "LOST",
    "DELIVERED",
}


def update_status(
    release_id: str,
    new_status: str,
):

    if new_status not in ALLOWED_STATUSES:
        print(
            f"❌ Недопустимый статус: {new_status}"
        )
        return 2

    delivery_directory = (
        DELIVERY_DIR
        / release_id
    )

    delivery_file = (
        delivery_directory
        / "delivery.json"
    )

    if not delivery_file.exists():
        print(
            "❌ Delivery package отсутствует."
        )
        print(
            "Сначала выполните: create <release_id>"
        )
        return 2

    delivery = load_json(
        delivery_file
    )

    if delivery is None:
        return 2

    old_status = delivery.get(
        "status"
    )

    delivery["status"] = new_status
    delivery["updated_at"] = now()

    delivery.setdefault(
        "events",
        []
    ).append(
        {
            "event":
                f"STATUS_{new_status}",

            "from":
                old_status,

            "to":
                new_status,

            "timestamp":
                now(),
        }
    )

    write_json(
        delivery_file,
        delivery,
    )

    write_delivery_markdown(
        delivery_directory,
        delivery,
    )

    build_manifest(
        delivery_directory,
        delivery,
    )

    print()
    print("=== DELIVERY STATUS ===")
    print()
    print(
        f"Delivery: {delivery['delivery_id']}"
    )
    print(
        f"Release:  {release_id}"
    )
    print(
        f"Status:   {old_status} → {new_status}"
    )
    print()
    print("✓ DELIVERY STATUS UPDATED")

    return 0


# ============================================================
# CREATE
# ============================================================

def create_delivery(release_id: str):

    print()
    print("======================================")
    print("A18 COMMERCIAL DELIVERY")
    print("======================================")
    print()
    print(f"Release ID: {release_id}")

    ok, release = verify_release(
        release_id
    )

    if not ok:
        print()
        print("DELIVERY: BLOCKED")
        return 2

    delivery = build_delivery(
        release_id,
        release,
    )

    delivery_directory = (
        DELIVERY_DIR
        / release_id
    )

    write_delivery_markdown(
        delivery_directory,
        delivery,
    )


    build_manifest(
        delivery_directory,
        delivery,
    )

    print()
    print("=== DELIVERY CREATED ===")
    print()
    print(
        f"Delivery ID: {delivery['delivery_id']}"
    )
    print(
        f"Company:     {delivery['company']}"
    )
    print(
        f"Process:     {delivery['process']}"
    )
    print(
        f"Status:      {delivery['status']}"
    )

    print()
    print("FILES:")

    print(
        f"  {delivery_directory / 'delivery.json'}"
    )

    print(
        f"  {delivery_directory / 'delivery.md'}"
    )

    print(
        f"  {delivery_directory / 'manifest.sha256.json'}"
    )

    print()
    print("COMMERCIAL DELIVERY: READY")

    return 0


# ============================================================
# VERIFY DELIVERY
# ============================================================

def verify_delivery(release_id: str):

    directory = (
        DELIVERY_DIR
        / release_id
    )

    delivery_file = (
        directory
        / "delivery.json"
    )

    delivery_md = (
        directory
        / "delivery.md"
    )

    manifest_file = (
        directory
        / "manifest.sha256.json"
    )

    print()
    print("=== A18 DELIVERY VERIFY ===")
    print()
    print(f"Release ID: {release_id}")

    if not delivery_file.exists():
        print("❌ delivery.json отсутствует")
        return 2

    if not delivery_md.exists():
        print("❌ delivery.md отсутствует")
        return 2

    if not manifest_file.exists():
        print("❌ manifest отсутствует")
        return 2

    delivery = load_json(
        delivery_file
    )

    manifest = load_json(
        manifest_file
    )

    if delivery is None or manifest is None:
        print("❌ DELIVERY PACKAGE CORRUPTED")
        return 2

    files = manifest.get(
        "files",
        {}
    )

    checks = {
        "delivery.json":
            sha256_file(delivery_file)
            == files.get("delivery.json"),

        "delivery.md":
            sha256_file(delivery_md)
            == files.get("delivery.md"),

        "release_id":
            delivery.get("release_id")
            == release_id,

        "source":
            delivery.get("source")
            == "APPROVED_COMMERCIAL_RELEASE",

        "immutable_source":
            delivery.get("immutable_source")
            is True,

        "delivery_id":
            bool(delivery.get("delivery_id")),
    }

    for name, result in checks.items():
        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    print()

    if all(checks.values()):
        print("DELIVERY VERIFIED")
        print("EXIT CODE 0")
        return 0

    print("DELIVERY VERIFY FAILED")
    print("EXIT CODE 2")
    return 2


# ============================================================
# LIST
# ============================================================

def list_deliveries():

    print()
    print("=== A18 COMMERCIAL DELIVERY REGISTRY ===")
    print()

    if not DELIVERY_DIR.exists():
        print("Deliveries: 0")
        return 0

    found = False

    for directory in sorted(
        DELIVERY_DIR.iterdir()
    ):

        if not directory.is_dir():
            continue

        delivery_file = (
            directory
            / "delivery.json"
        )

        if not delivery_file.exists():
            continue

        delivery = load_json(
            delivery_file
        )

        if not delivery:
            continue

        found = True

        print(
            f"[{delivery.get('delivery_id')}] "
            f"{delivery.get('company')} | "
            f"{delivery.get('process')} | "
            f"RELEASE {delivery.get('release_id')} | "
            f"{delivery.get('status')}"
        )

    if not found:
        print("Deliveries: 0")

    print()

    return 0


# ============================================================
# CLI
# ============================================================

def main():

    if len(sys.argv) < 2:

        print(
            """
A18 OS — Commercial Delivery Engine v1.0

Commands:

  create <release_id>
      создать delivery package
      только из APPROVED release

  verify <release_id>
      проверить delivery package

  status <release_id> <STATUS>
      изменить коммерческий статус

  list
      список delivery

Statuses:

  READY_TO_SEND
  SENT
  NEGOTIATION
  WON
  LOST
  DELIVERED
"""
        )

        return 0

    command = sys.argv[1]

    if command == "create":

        if len(sys.argv) < 3:
            print("❌ Укажите release_id")
            return 1

        return create_delivery(
            sys.argv[2]
        )

    if command == "verify":

        if len(sys.argv) < 3:
            print("❌ Укажите release_id")
            return 1

        return verify_delivery(
            sys.argv[2]
        )

    if command == "status":

        if len(sys.argv) < 4:
            print(
                "❌ Использование: "
                "status <release_id> <STATUS>"
            )
            return 1

        return update_status(
            sys.argv[2],
            sys.argv[3],
        )

    if command == "list":
        return list_deliveries()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
