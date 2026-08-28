#!/usr/bin/env python3

import json
import sys
from pathlib import Path


BASE = Path.home() / "AntiVavilon"


def load(release):
    path = (
        BASE
        / "data"
        / "market_validation"
        / "control"
        / release
    )

    def read_json(name):
        p = path / name
        if not p.exists():
            return None
        return json.loads(p.read_text())

    return {
        "state": read_json("commercial_state.json"),
        "qualification": read_json("commercial_qualification.json"),
        "opportunity": read_json("commercial_opportunity.json"),
        "deal": read_json("commercial_deal.json"),
        "contract": read_json("commercial_contract.json"),
        "invoice": read_json("commercial_invoice.json"),
        "payment": read_json("commercial_payment.json"),
    }


def check(release, action):

    data = load(release)

    state = data["state"] or {}
    qualification = data["qualification"] or {}
    opportunity = data["opportunity"] or {}

    deal = data["deal"]
    contract = data["contract"]
    invoice = data["invoice"]
    payment = data["payment"]

    active = (
        state.get("state") == "ACTIVE"
    )

    qualified = (
        qualification
        .get("qualification_gate", {})
        .get("qualified") is True
    )

    opportunity_open = (
        opportunity
        .get("opportunity", {})
        .get("status") == "OPEN"
    )

    deal_exists = (
        isinstance(deal, dict)
        and deal.get("deal_id")
        == f"deal_{release}_001"
    )

    deal_open = (
        isinstance(deal, dict)
        and deal.get("status") == "OPEN"
    )

    contract_exists = (
        isinstance(contract, dict)
        and contract.get("contract_id")
        == f"contract_{release}_001"
    )

    contract_signed = (
        contract_exists
        and contract.get("status") == "SIGNED"
        and contract.get("commercial_state", {})
        .get("contract_signed") is True
    )

    invoice_exists = (
        isinstance(invoice, dict)
        and invoice.get("invoice_id")
        == f"invoice_{release}_001"
    )

    invoice_created = (
        invoice_exists
        and invoice.get("status") == "CREATED"
    )

    invoice_sent = (
        invoice_exists
        and invoice.get("status") == "SENT"
        and invoice.get("commercial_state", {})
        .get("invoice_sent") is True
    )

    payment_received = (
        isinstance(payment, dict)
        and payment.get("status") == "RECEIVED"
        and payment.get("stage") == "PAYMENT_RECEIVED"
        and payment.get("amount_verified") is True
        and payment.get("invoice_match") is True
    )


    revenue_realized = (
        (
            isinstance(invoice, dict)
            and invoice.get("commercial_state", {})
            .get("revenue_realized") is True
        )
        or
        (
            isinstance(contract, dict)
            and contract.get("commercial_state", {})
            .get("revenue_realized") is True
        )
        or
        (
            isinstance(deal, dict)
            and deal.get("commercial_state", {})
            .get("revenue_realized") is True
        )
    )

    guards = {

        # DEAL
        "deal":
            active
            and opportunity_open
            and qualified
            and deal_exists
            and deal_open,

        # CREATE CONTRACT
        "contract":
            active
            and qualified
            and deal_exists
            and deal_open
            and not contract_exists,

        # CREATE INVOICE
        #
        # Разрешено только один раз:
        # договор подписан,
        # invoice ещё отсутствует.
        "invoice":
            active
            and qualified
            and deal_exists
            and deal_open
            and contract_signed
            and not invoice_exists,

        # SEND INVOICE
        #
        # Разрешено только после фактического
        # создания invoice и до его отправки.
        "send_invoice":
            active
            and qualified
            and deal_exists
            and deal_open
            and contract_signed
            and invoice_created
            and not invoice_sent,

        # PAYMENT
        #
        # Разрешён только после SENT.
        "payment":
            active
            and qualified
            and deal_exists
            and deal_open
            and contract_signed
            and invoice_sent
            and not payment_received,

        # CLOSURE
        #
        # Разрешено только после оплаты.
        "closure":
            active
            and qualified
            and deal_exists
            and deal_open
            and contract_signed
            and payment_received
            and not revenue_realized,
    }

    allowed = guards.get(action, False)

    result = {
        "release_id": release,
        "action": action,
        "allowed": allowed,

        "guards": guards,

        "state": state.get("state"),
        "qualification": qualification.get("status"),
        "qualified": qualified,

        "deal": {
            "exists": deal_exists,
            "status": (
                deal.get("status")
                if isinstance(deal, dict)
                else None
            ),
            "stage": (
                deal.get("stage")
                if isinstance(deal, dict)
                else None
            ),
        },

        "contract": {
            "exists": contract_exists,
            "status": (
                contract.get("status")
                if isinstance(contract, dict)
                else None
            ),
            "signed": contract_signed,
        },

        "invoice": {
            "exists": invoice_exists,
            "status": (
                invoice.get("status")
                if isinstance(invoice, dict)
                else None
            ),
            "created": invoice_created,
            "sent": invoice_sent,
        },

        "commercial_state": {
            "invoice_created": invoice_created,
            "invoice_sent": invoice_sent,
            "payment_received": payment_received,
            "revenue_realized": revenue_realized,
        },
    }

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )

    return 0 if allowed else 2


def usage():
    print(
        "usage: commercial_guard.py "
        "<release_id> "
        "<deal|contract|invoice|send_invoice|payment|closure>"
    )


if __name__ == "__main__":

    if len(sys.argv) != 3:
        usage()
        raise SystemExit(1)

    raise SystemExit(
        check(
            sys.argv[1],
            sys.argv[2],
        )
    )
