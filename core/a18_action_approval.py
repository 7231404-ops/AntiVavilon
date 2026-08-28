#!/usr/bin/env python3

"""
A18 Action Approval Engine v1.0

Controls explicit human approval of Action Resolution proposals.

SAFE MODE:
- no automatic approval
- no automatic DB writes
- no client communication
- every proposal receives a unique proposal_id
- approval metadata is immutable once created

The engine prepares an auditable approval decision.
"""

import hashlib
import json
import uuid
from datetime import datetime, timezone


ENGINE = "A18 Action Approval Engine"
VERSION = "1.0"


def utc_now():
    return datetime.now(
        timezone.utc
    ).isoformat()


def canonical_hash(payload):
    raw = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(raw).hexdigest()


def create_proposal(proposal):
    """
    Convert an Action Resolution proposal into
    an auditable approval request.

    READ ONLY with respect to business DB.
    """

    created_at = utc_now()

    proposal_id = (
        "APR-"
        + datetime.now().strftime("%Y%m%d")
        + "-"
        + uuid.uuid4().hex[:10].upper()
    )

    body = {
        "proposal_id": proposal_id,
        "engine": ENGINE,
        "version": VERSION,
        "created_at": created_at,

        "source": {
            "record_id": proposal.get("id"),
            "client": proposal.get("client"),
            "product": proposal.get("product"),
            "current_integrity":
                proposal.get(
                    "current_integrity",
                    "UNKNOWN",
                ),
        },

        "resolution":
            proposal.get(
                "resolution",
                "MANUAL_REVIEW",
            ),

        "recommended_action":
            proposal.get(
                "recommended_action",
                "",
            ),

        "current_value": {
            "deadline":
                proposal.get(
                    "current_deadline"
                ),
        },

        "proposed_value": {
            "deadline":
                proposal.get(
                    "suggested_deadline"
                ),
            "priority":
                proposal.get(
                    "suggested_priority"
                ),
        },

        "decision": {
            "status": "PENDING",
            "approved_by": None,
            "approved_at": None,
            "reason": None,
        },

        "execution": {
            "status": "NOT_EXECUTED",
            "write_allowed": False,
        },
    }

    body["proposal_hash"] = canonical_hash(body)

    return body


def approve(
    proposal,
    approved_by,
    reason,
):
    """
    Produce an approval decision.

    IMPORTANT:
    This function DOES NOT write to the DB.
    """

    if not approved_by:
        raise ValueError(
            "approved_by is required"
        )

    if not reason or not reason.strip():
        raise ValueError(
            "approval reason is required"
        )

    approved = json.loads(
        json.dumps(
            proposal,
            ensure_ascii=False,
        )
    )

    approved["decision"] = {
        "status": "APPROVED",
        "approved_by": approved_by,
        "approved_at": utc_now(),
        "reason": reason.strip(),
    }

    approved["execution"] = {
        "status": "AUTHORIZED",
        "write_allowed": True,
    }

    approved["approval_hash"] = canonical_hash(
        approved
    )

    return approved


def reject(
    proposal,
    rejected_by,
    reason,
):
    """
    Produce a rejection decision.

    No DB write.
    """

    if not rejected_by:
        raise ValueError(
            "rejected_by is required"
        )

    if not reason or not reason.strip():
        raise ValueError(
            "rejection reason is required"
        )

    rejected = json.loads(
        json.dumps(
            proposal,
            ensure_ascii=False,
        )
    )

    rejected["decision"] = {
        "status": "REJECTED",
        "approved_by": rejected_by,
        "approved_at": utc_now(),
        "reason": reason.strip(),
    }

    rejected["execution"] = {
        "status": "BLOCKED",
        "write_allowed": False,
    }

    rejected["rejection_hash"] = canonical_hash(
        rejected
    )

    return rejected
