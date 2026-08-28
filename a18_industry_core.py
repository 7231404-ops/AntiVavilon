#!/usr/bin/env python3

"""
A18 Industry Core V1.0

Universal enterprise industry loader.

Supports:
- Transport
- Factory
- Agro

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

INDUSTRIES = ROOT / "industries"


def load_profile(industry):

    profile = INDUSTRIES / f"{industry}.json"

    if not profile.exists():
        return {
            "error": "PROFILE_NOT_FOUND",
            "industry": industry
        }

    return json.loads(
        profile.read_text(
            encoding="utf-8"
        )
    )


def available_profiles():

    return [
        p.stem
        for p in INDUSTRIES.glob("*.json")
    ]


def analyze(industry):

    profile = load_profile(industry)

    if "error" in profile:
        return profile

    return {

        "system": "A18.SYSTEMS",

        "module":
            "Industry Core V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "industry":
            profile["industry"],

        "name":
            profile["name"],

        "kpi":
            profile["kpi"],

        "alerts":
            profile["alerts"]
    }


def report():

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Industry Core V1.0",

        "profiles":
            available_profiles(),

        "status":
            "READY"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            report(),
            ensure_ascii=False,
            indent=2
        )
    )
