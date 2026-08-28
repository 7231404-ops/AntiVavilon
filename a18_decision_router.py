#!/usr/bin/env python3

"""
A18 Decision Router V1.0

Routes executive decisions
to responsible departments.

OPERATIONAL
"""

import json
from datetime import datetime

import a18_enterprise_brain


ROUTING = {

    "SUPPLY": {
        "owner": "SUPPLY_MANAGER",
        "department": "PROCUREMENT",
        "deadline_days": 7
    },

    "OPERATIONS": {
        "owner": "OPERATIONS_MANAGER",
        "department": "EXECUTION_CONTROL",
        "deadline_days": 3
    },

    "FINANCE": {
        "owner": "FINANCE_MANAGER",
        "department": "FINANCE",
        "deadline_days": 5
    },

    "MAINTENANCE": {
        "owner": "CHIEF_ENGINEER",
        "department": "MAINTENANCE",
        "deadline_days": 5
    }
}


def route_decisions():

    brain = (
        a18_enterprise_brain
        .analyze_signals()
    )

    tasks = []

    for decision in brain["decisions"]:

        area = decision.get("area")

        route = ROUTING.get(
            area,
            {
                "owner": "EXECUTIVE",
                "department": "MANAGEMENT",
                "deadline_days": 7
            }
        )

        tasks.append({

            "id":
                len(tasks) + 1,

            "area":
                area,

            "problem":
                decision["problem"],

            "action":
                decision["action"],

            "owner":
                route["owner"],

            "department":
                route["department"],

            "deadline_days":
                route["deadline_days"],

            "status":
                "ASSIGNED",

            "created":
                datetime.now().isoformat()

        })


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Decision Router V1.0",

        "mode":
            "OPERATIONAL",

        "priority":
            brain["priority"],

        "tasks_created":
            len(tasks),

        "tasks":
            tasks

    }


def route_ktj_signal(*args, **kwargs):
    """
    KTJ backward-compatible routing wrapper.

    Preserves the original KTJ signal fields while adding
    executive routing metadata.

    The downstream KTJ alert layer expects:
      - risk_count
      - deviation_liters
      - deviation_pct

    The executive router may return:
      - system
      - module
      - mode
      - priority
      - tasks
      - tasks_created

    This wrapper combines both contracts.
    """

    signal = kwargs.get("signal")

    if signal is None and args:
        signal = args[0]

    if signal is None:
        signal = {}

    if not isinstance(signal, dict):
        signal = {}

    # Execute the current executive router.
    routed = route_decisions()

    if not isinstance(routed, dict):
        routed = {}

    # Preserve the original KTJ signal contract.
    result = dict(signal)

    # Overlay executive routing output.
    result.update(routed)

    # Explicit compatibility defaults.
    result["risk_count"] = signal.get(
        "risk_count",
        routed.get("risk_count", 0)
    )

    result["deviation_liters"] = signal.get(
        "deviation_liters",
        routed.get("deviation_liters", 0)
    )

    result["deviation_pct"] = signal.get(
        "deviation_pct",
        routed.get("deviation_pct", 0)
    )

    result["risks"] = signal.get(
        "risks",
        routed.get("risks", [])
    )

    result["decision"] = signal.get(
        "decision",
        routed.get("decision", "NO_DECISION")
    )

    result["domain"] = signal.get(
        "domain",
        routed.get("domain", "KTJ")
    )

    # Telegram v1.3 compatibility.
    #
    # Expected legacy contract:
    #
    # report["domains"]["KTJ"]
    #
    # and:
    #
    # report["top_priority"]
    #
    # Preserve the modern flat contract as well.

    ktj_payload = {
        "domain": result["domain"],
        "risk_count": result["risk_count"],
        "deviation_liters": result["deviation_liters"],
        "deviation_pct": result["deviation_pct"],
        "risks": result["risks"],
        "decision": result["decision"],
        "priority": result.get("priority", "NORMAL"),
        "action": (
            result.get("decision")
            or "Проверить выявленное отклонение KTJ."
        ),
    }

    # If the original signal already contains a valid
    # nested KTJ payload, preserve it and enrich missing fields.
    signal_domains = signal.get("domains")

    if isinstance(signal_domains, dict):
        signal_ktj = signal_domains.get("KTJ")

        if isinstance(signal_ktj, dict):
            merged_ktj = dict(signal_ktj)

            for key, value in ktj_payload.items():
                if key not in merged_ktj:
                    merged_ktj[key] = value

            ktj_payload = merged_ktj

    result["domains"] = {
        "KTJ": ktj_payload
    }

    # ============================================================
    # EXECUTIVE COMMAND CENTER COMPATIBILITY CONTRACT
    #
    # a18_executive_command_center.py expects these fields
    # at the top level of the KTJ decision object.
    #
    # Keep the canonical nested KTJ payload intact while exposing
    # the legacy flat fields required by downstream consumers.
    # ============================================================

    result["action"] = ktj_payload.get(
        "action",
        result.get("decision", "NO_DECISION")
    )

    result["reason"] = ktj_payload.get(
        "reason",
        result.get("decision", "Выявлен риск KTJ.")
    )

    result["required_action"] = ktj_payload.get(
        "required_action",
        result["action"]
    )

    # Legacy Telegram v1.3 expects top_priority.
    risks = result.get("risks", [])

    if isinstance(risks, list) and risks:
        first_risk = risks[0]

        if isinstance(first_risk, dict):
            top_priority = dict(first_risk)

            if "reason" not in top_priority:
                top_priority["reason"] = (
                    result.get("decision")
                    or "Выявлен риск KTJ."
                )
        else:
            top_priority = {
                "reason": str(first_risk)
            }
    else:
        top_priority = {
            "reason": (
                result.get("decision")
                or "Риски не выявлены."
            )
        }

    result["top_priority"] = top_priority

    # ============================================================
    # Telegram v1.3 COMPLETE CONTRACT
    #
    # build_message() requires:
    #   report["domains"]["KTJ"]
    #   report["top_priority"]
    #   report["overall_status"]
    #   report["next_action"]
    #
    # Keep all fields at the top level for legacy compatibility.
    # ============================================================

    # ============================================================
    # A18 KTJ SEMANTIC STATUS ENGINE v1.0
    #
    # IMPORTANT:
    # Do not expose "В НОРМЕ" when a real operational risk exists.
    #
    # Status hierarchy:
    #
    #   CRITICAL / deviation >= 5% / risk_count > 0
    #       -> 🚨 КРИТИЧЕСКОЕ ОТКЛОНЕНИЕ
    #
    #   risk_count > 0
    #       -> ⚠️ ТРЕБУЕТ ВНИМАНИЯ
    #
    #   no risks
    #       -> ✅ В НОРМЕ
    #
    # This is derived from operational facts, not from the
    # generic router status "ROUTED".
    # ============================================================

    try:
        semantic_risk_count = int(
            result.get("risk_count", 0) or 0
        )
    except (TypeError, ValueError):
        semantic_risk_count = 0

    try:
        semantic_deviation_pct = abs(
            float(
                result.get(
                    "deviation_pct",
                    0
                ) or 0
            )
        )
    except (TypeError, ValueError):
        semantic_deviation_pct = 0.0

    semantic_priority = str(
        result.get(
            "priority",
            "NORMAL"
        )
        or "NORMAL"
    ).upper()

    if (
        semantic_priority == "CRITICAL"
        or semantic_risk_count > 0
        and semantic_deviation_pct >= 5.0
    ):
        semantic_overall_status = (
            "🚨 КРИТИЧЕСКОЕ ОТКЛОНЕНИЕ"
        )

    elif semantic_risk_count > 0:
        semantic_overall_status = (
            "⚠️ ТРЕБУЕТ ВНИМАНИЯ"
        )

    else:
        semantic_overall_status = (
            "✅ В НОРМЕ"
        )

    result["overall_status"] = (
        semantic_overall_status
    )

    # Prefer the explicit risk action if available.
    next_action = None

    if isinstance(risks, list) and risks:
        first_risk = risks[0]

        if isinstance(first_risk, dict):
            next_action = first_risk.get("action")

    if not next_action:
        next_action = (
            result.get("decision")
            or top_priority.get("reason")
            or "Проверить выявленное отклонение KTJ."
        )

    result["next_action"] = next_action

    # Ensure the nested KTJ payload has the action expected
    # by Telegram v1.3.
    result["domains"]["KTJ"]["action"] = (
        result["domains"]["KTJ"].get("action")
        or next_action
    )

    # Keep scalar and nested contracts simultaneously.
    result["status"] = "ROUTED"

    return result

