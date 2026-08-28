#!/usr/bin/env python3
"""
A18 OS — Commercial Deal Ledger v1.0

Pipeline:

    VERIFIED EVIDENCE
          ↓
    VERIFIED PROOF
          ↓
    VERIFIED OFFER
          ↓
    APPROVED RELEASE
          ↓
    DELIVERY SENT
          ↓
    COMMERCIAL DEAL
          ↓
    NEGOTIATION
          ↓
    CONTRACT
          ↓
    PAID
          ↓
    IMPLEMENTATION
          ↓
    RESULT_VERIFIED
          ↓
    WON / LOST

Deal Ledger НЕ изменяет:
    proof
    offer
    release
    delivery

Deal является отдельным коммерческим журналом.
Каждое изменение статуса фиксируется в events.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

DELIVERY_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "deliveries"
)

DEAL_DIR = (
    BASE_DIR
    / "data"
    / "market_validation"
    / "deals"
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
# DELIVERY
# ============================================================

def load_delivery(release_id: str):

    directory = DELIVERY_DIR / release_id

    delivery_file = (
        directory
        / "delivery.json"
    )

    manifest_file = (
        directory
        / "manifest.sha256.json"
    )

    if not delivery_file.exists():
        return None, "delivery.json отсутствует"

    if not manifest_file.exists():
        return None, "delivery manifest отсутствует"

    delivery = load_json(
        delivery_file
    )

    manifest = load_json(
        manifest_file
    )

    if delivery is None:
        return None, "delivery.json повреждён"

    if manifest is None:
        return None, "delivery manifest повреждён"

    files = manifest.get(
        "files",
        {}
    )

    if (
        sha256_file(delivery_file)
        != files.get("delivery.json")
    ):
        return None, "SHA-256 delivery.json FAIL"

    if delivery.get("release_id") != release_id:
        return None, "release_id mismatch"

    if delivery.get("source") != "APPROVED_COMMERCIAL_RELEASE":
        return None, "invalid delivery source"

    if delivery.get("immutable_source") is not True:
        return None, "immutable_source != true"

    return delivery, None


# ============================================================
# DEAL
# ============================================================

def build_deal(release_id: str, delivery: dict):

    deal_directory = (
        DEAL_DIR
        / release_id
    )

    deal_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    deal_file = (
        deal_directory
        / "deal.json"
    )

    existing = load_json(
        deal_file
    )

    if existing:
        return existing

    deal = {

        "deal_version":
            "1.0",

        "deal_id":
            f"deal_{release_id}",

        "release_id":
            release_id,

        "delivery_id":
            delivery.get("delivery_id"),

        "proof_id":
            delivery.get("proof_id"),

        "company":
            delivery.get("company"),

        "process":
            delivery.get("process"),

        "status":
            "SENT",

        "created_at":
            now(),

        "updated_at":
            now(),

        "commercial_value": {

            "improvement_percent":
                delivery.get(
                    "commercial_value",
                    {}
                ).get(
                    "improvement_percent"
                ),

            "monthly_kzt":
                delivery.get(
                    "commercial_value",
                    {}
                ).get(
                    "monthly_kzt"
                ),

            "annual_kzt":
                delivery.get(
                    "commercial_value",
                    {}
                ).get(
                    "annual_kzt"
                ),
        },

        "commercial": {

            "offer_price_kzt":
                None,

            "discount_kzt":
                0,

            "contract_value_kzt":
                None,

            "payment_received_kzt":
                0,
        },

        "events": [

            {
                "event":
                    "DEAL_CREATED",

                "from":
                    None,

                "to":
                    "SENT",

                "timestamp":
                    now(),

                "release_id":
                    release_id,
            }
        ],

        "source":
            "COMMERCIAL_DELIVERY",

        "immutable_source":
            True,
    }

    write_json(
        deal_file,
        deal,
    )

    return deal


# ============================================================
# MARKDOWN
# ============================================================

def write_deal_markdown(
    directory: Path,
    deal: dict,
):

    value = deal.get(
        "commercial_value",
        {}
    )

    commercial = deal.get(
        "commercial",
        {}
    )

    text = f"""# A18 COMMERCIAL DEAL

## Client

**{deal.get("company")}**

## Process

**{deal.get("process")}**

## Deal

`{deal.get("deal_id")}`

## Release

`{deal.get("release_id")}`

## Delivery

`{deal.get("delivery_id")}`

## Proof

`{deal.get("proof_id")}`

---

## Validated Value

Improvement:

**{value.get("improvement_percent")}%**

Monthly value:

**{value.get("monthly_kzt")} ₸**

Annual value:

**{value.get("annual_kzt")} ₸**

---

## Status

**{deal.get("status")}**

---

## Commercial State

Offer price:

**{commercial.get("offer_price_kzt")} ₸**

Discount:

**{commercial.get("discount_kzt")} ₸**

Contract value:

**{commercial.get("contract_value_kzt")} ₸**

Payment received:

**{commercial.get("payment_received_kzt")} ₸**

---

SOURCE:

`COMMERCIAL_DELIVERY`

A18.SYSTEMS

Evidence → Proof → Offer → Gate → Release → Delivery → Deal
"""

    (directory / "deal.md").write_text(
        text,
        encoding="utf-8",
    )



# ============================================================
# MANIFEST
# ============================================================

def build_manifest(
    directory: Path,
    deal: dict,
):

    files = {}

    for path in sorted(
        directory.iterdir()
    ):

        if not path.is_file():
            continue

        if path.name == "manifest.sha256.json":
            continue

        files[path.name] = sha256_file(
            path
        )

    manifest = {

        "manifest_version":
            "1.0",

        "deal_id":
            deal["deal_id"],

        "release_id":
            deal["release_id"],

        "delivery_id":
            deal["delivery_id"],

        "proof_id":
            deal["proof_id"],

        "generated_at":
            now(),

        "files":
            files,
    }

    write_json(
        directory
        / "manifest.sha256.json",
        manifest,
    )


# ============================================================
# STATUS MACHINE
# ============================================================

ALLOWED_TRANSITIONS = {

    "SENT": {
        "CONTACTED",
        "NEGOTIATION",
        "LOST",
    },

    "CONTACTED": {
        "MEETING",
        "NEGOTIATION",
        "LOST",
    },

    "MEETING": {
        "NEGOTIATION",
        "LOST",
    },

    "NEGOTIATION": {
        "PROPOSAL_ACCEPTED",
        "CONTRACT",
        "LOST",
    },

    "PROPOSAL_ACCEPTED": {
        "CONTRACT",
        "LOST",
    },

    "CONTRACT": {
        "PAID",
        "LOST",
    },

    "PAID": {
        "IMPLEMENTATION",
        "LOST",
    },

    "IMPLEMENTATION": {
        "RESULT_VERIFIED",
        "LOST",
    },

    "RESULT_VERIFIED": {
        "WON",
        "LOST",
    },

    "WON": set(),

    "LOST": set(),
}


VALID_STATUSES = set(
    ALLOWED_TRANSITIONS.keys()
) | {
    "CONTACTED",
    "MEETING",
    "NEGOTIATION",
    "PROPOSAL_ACCEPTED",
    "CONTRACT",
    "PAID",
    "IMPLEMENTATION",
    "RESULT_VERIFIED",
}


def update_status(
    release_id: str,
    new_status: str,
):

    if new_status not in VALID_STATUSES:

        print(
            f"❌ Unknown status: {new_status}"
        )

        return 2

    directory = (
        DEAL_DIR
        / release_id
    )

    deal_file = (
        directory
        / "deal.json"
    )

    if not deal_file.exists():

        print(
            "❌ Deal отсутствует."
        )

        print(
            "Сначала выполните:"
        )

        print(
            f"  create {release_id}"
        )

        return 2

    deal = load_json(
        deal_file
    )

    if deal is None:
        return 2

    old_status = deal.get(
        "status"
    )

    if old_status == new_status:

        print(
            f"✓ Deal уже находится в статусе {new_status}"
        )

        return 0

    allowed = ALLOWED_TRANSITIONS.get(
        old_status,
        set()
    )

    if new_status not in allowed:

        print()
        print(
            "❌ INVALID COMMERCIAL TRANSITION"
        )

        print(
            f"Current: {old_status}"
        )

        print(
            f"Requested: {new_status}"
        )

        print(
            "Allowed:"
        )

        for status in sorted(allowed):
            print(
                f"  → {status}"
            )

        return 2

    deal["status"] = new_status
    deal["updated_at"] = now()

    deal.setdefault(
        "events",
        []
    ).append(

        {
            "event":
                "STATUS_CHANGE",

            "from":
                old_status,

            "to":
                new_status,

            "timestamp":
                now(),
        }
    )

    write_json(
        deal_file,
        deal,
    )

    write_deal_markdown(
        directory,
        deal,
    )

    build_manifest(
        directory,
        deal,
    )

    print()
    print(
        "=== COMMERCIAL DEAL STATUS ==="
    )

    print(
        f"Deal:    {deal['deal_id']}"
    )

    print(
        f"Company: {deal['company']}"
    )

    print(
        f"Status:  {old_status} → {new_status}"
    )

    print()
    print(
        "✓ STATUS UPDATED"
    )

    return 0


# ============================================================
# CREATE
# ============================================================

def create_deal(release_id: str):

    print()
    print(
        "======================================"
    )

    print(
        "A18 COMMERCIAL DEAL"
    )

    print(
        "======================================"
    )

    print()
    print(
        f"Release ID: {release_id}"
    )

    delivery, error = load_delivery(
        release_id
    )

    if delivery is None:

        print()
        print(
            f"❌ {error}"
        )

        print()
        print(
            "DEAL: BLOCKED"
        )

        return 2

    if delivery.get("status") not in {
        "SENT",
        "NEGOTIATION",
        "WON",
        "LOST",
        "DELIVERED",
    }:

        print()
        print(
            "❌ Delivery ещё не отправлена."
        )

        print(
            f"Current delivery status: "
            f"{delivery.get('status')}"
        )

        print()
        print(
            "Сначала:"
        )

        print(
            f"  commercial_delivery.py "
            f"status {release_id} SENT"
        )

        return 2

    deal = build_deal(
        release_id,
        delivery,
    )

    directory = (
        DEAL_DIR
        / release_id
    )

    write_deal_markdown(
        directory,
        deal,
    )


    build_manifest(
        directory,
        deal,
    )

    print()
    print(
        "=== DEAL CREATED ==="
    )

    print()
    print(
        f"Deal ID:   {deal['deal_id']}"
    )

    print(
        f"Company:   {deal['company']}"
    )

    print(
        f"Process:   {deal['process']}"
    )

    print(
        f"Status:    {deal['status']}"
    )

    print()
    print(
        "FILES:"
    )

    print(
        f"  {directory / 'deal.json'}"
    )

    print(
        f"  {directory / 'deal.md'}"
    )

    print(
        f"  {directory / 'manifest.sha256.json'}"
    )

    print()
    print(
        "COMMERCIAL DEAL: READY"
    )

    return 0


# ============================================================
# VERIFY
# ============================================================

def verify_deal(release_id: str):

    directory = (
        DEAL_DIR
        / release_id
    )

    deal_file = (
        directory
        / "deal.json"
    )

    deal_md = (
        directory
        / "deal.md"
    )

    manifest_file = (
        directory
        / "manifest.sha256.json"
    )

    print()
    print(
        "=== A18 COMMERCIAL DEAL VERIFY ==="
    )

    print()
    print(
        f"Release ID: {release_id}"
    )

    if not deal_file.exists():

        print(
            "❌ deal.json отсутствует"
        )

        return 2

    if not deal_md.exists():

        print(
            "❌ deal.md отсутствует"
        )

        return 2

    if not manifest_file.exists():

        print(
            "❌ manifest отсутствует"
        )

        return 2

    deal = load_json(
        deal_file
    )

    manifest = load_json(
        manifest_file
    )

    if deal is None or manifest is None:

        print(
            "❌ DEAL PACKAGE CORRUPTED"
        )

        return 2

    files = manifest.get(
        "files",
        {}
    )

    checks = {

        "deal.json":
            sha256_file(deal_file)
            == files.get("deal.json"),

        "deal.md":
            sha256_file(deal_md)
            == files.get("deal.md"),

        "release_id":
            deal.get("release_id")
            == release_id,

        "delivery_id":
            bool(deal.get("delivery_id")),

        "proof_id":
            bool(deal.get("proof_id")),

        "source":
            deal.get("source")
            == "COMMERCIAL_DELIVERY",

        "immutable_source":
            deal.get("immutable_source")
            is True,

        "status":
            deal.get("status")
            in VALID_STATUSES,

        "events":
            isinstance(
                deal.get("events"),
                list
            ),
    }

    for name, result in checks.items():

        print(
            f"{'✓' if result else '✗'} "
            f"{name.upper()}"
        )

    print()

    if all(checks.values()):

        print(
            "COMMERCIAL DEAL VERIFIED"
        )

        print(
            "EXIT CODE 0"
        )

        return 0

    print(
        "COMMERCIAL DEAL VERIFY FAILED"
    )

    print(
        "EXIT CODE 2"
    )

    return 2


# ============================================================
# LIST
# ============================================================

def list_deals():

    print()
    print(
        "=== A18 COMMERCIAL DEAL REGISTRY ==="
    )

    print()

    if not DEAL_DIR.exists():

        print(
            "Deals: 0"
        )

        return 0

    found = False

    for directory in sorted(
        DEAL_DIR.iterdir()
    ):

        if not directory.is_dir():
            continue

        deal_file = (
            directory
            / "deal.json"
        )

        if not deal_file.exists():
            continue

        deal = load_json(
            deal_file
        )

        if not deal:
            continue

        found = True

        value = deal.get(
            "commercial_value",
            {}
        )

        print(
            f"[{deal.get('deal_id')}] "
            f"{deal.get('company')} | "
            f"{deal.get('process')} | "
            f"{deal.get('status')} | "
            f"{value.get('annual_kzt')} ₸/year"
        )

    if not found:

        print(
            "Deals: 0"
        )

    print()

    return 0


# ============================================================
# PIPELINE
# ============================================================

def pipeline():

    print()
    print(
        "=== A18 COMMERCIAL PIPELINE ==="
    )

    print()

    counters = {}

    if not DEAL_DIR.exists():

        print(
            "Deals: 0"
        )

        return 0

    for directory in DEAL_DIR.iterdir():

        if not directory.is_dir():
            continue

        deal_file = (
            directory
            / "deal.json"
        )

        if not deal_file.exists():
            continue

        deal = load_json(
            deal_file
        )

        if not deal:
            continue

        status = deal.get(
            "status",
            "UNKNOWN"
        )

        counters[status] = (
            counters.get(status, 0)
            + 1
        )

    if not counters:

        print(
            "Deals: 0"
        )

        return 0

    for status in sorted(counters):

        print(
            f"{status:20} "
            f"{counters[status]}"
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
A18 OS — Commercial Deal Ledger v1.0

Commands:

  create <release_id>
      создать Deal только из SENT Delivery

  verify <release_id>
      проверить Deal

  status <release_id> <STATUS>
      изменить статус с контролем переходов

  list
      список сделок

  pipeline
      агрегированная коммерческая воронка

Statuses:

  SENT
  CONTACTED
  MEETING
  NEGOTIATION
  PROPOSAL_ACCEPTED
  CONTRACT
  PAID
  IMPLEMENTATION
  RESULT_VERIFIED
  WON
  LOST
"""
        )

        return 0

    command = sys.argv[1]

    if command == "create":

        if len(sys.argv) < 3:

            print(
                "❌ Укажите release_id"
            )

            return 1

        return create_deal(
            sys.argv[2]
        )

    if command == "verify":

        if len(sys.argv) < 3:

            print(
                "❌ Укажите release_id"
            )

            return 1

        return verify_deal(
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

        return list_deals()

    if command == "pipeline":

        return pipeline()

    print(
        f"❌ Неизвестная команда: {command}"
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
