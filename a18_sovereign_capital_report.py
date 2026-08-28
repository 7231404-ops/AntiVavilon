#!/usr/bin/env python3

"""
A18 Sovereign Capital Report V1.0

Executive capital allocation report.

Audience:
- OWNER
- BANK
- MINISTRY
- ENTERPRISE

OPERATIONAL
"""

import json
from datetime import datetime


def build_report(view="OWNER"):

    try:
        import a18_capital_governor as governor

        data = governor.govern()

    except Exception as e:

        return {
            "error": str(e)
        }


    decisions = data.get(
        "decisions",
        []
    )


    invest = [
        x for x in decisions
        if x.get("capital_decision") == "RELEASE_CAPITAL"
    ]

    pilot = [
        x for x in decisions
        if x.get("capital_decision") == "PILOT_CAPITAL"
    ]

    analysis = [
        x for x in decisions
        if x.get("capital_decision") == "REQUEST_ANALYSIS"
    ]


    if view == "OWNER":

        focus = {
            "goal":
                "MAXIMIZE_ENTERPRISE_VALUE",

            "question":
                "Куда направить капитал?",

            "recommendation":
                "INVEST_IN_PROVEN_VALUE"
        }


    elif view == "BANK":

        focus = {
            "goal":
                "CONTROL_CREDIT_RISK",

            "question":
                "Можно ли финансировать?",

            "recommendation":
                "FINANCE_TRANSPARENT_PROJECTS"
        }


    elif view == "MINISTRY":

        focus = {
            "goal":
                "MAXIMIZE_PUBLIC_EFFECT",

            "question":
                "Где вложения дадут эффект?",

            "recommendation":
                "DIRECT_RESOURCES_TO_HIGH_IMPACT_AREAS"
        }


    else:

        focus = {
            "goal":
                "EXECUTE_OPERATIONS",

            "question":
                "Что делать первым?",

            "recommendation":
                "FOLLOW_PRIORITY"
        }


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Sovereign Capital Report V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "stakeholder":
            view,

        "capital_summary":
            {
                "projects_reviewed":
                    len(decisions),

                "release":
                    len(invest),

                "pilot":
                    len(pilot),

                "analysis_required":
                    len(analysis)
            },

        "decision_focus":
            focus,

        "capital_direction":
            {
                "invest_now":
                    invest,

                "pilot_first":
                    pilot,

                "analyze_before_funding":
                    analysis
            },

        "executive_message":
            "CAPITAL_FOLLOWS_VERIFIED_VALUE"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
