#!/usr/bin/env python3

"""
A18 TCHE-20 Identity Layer V1.0

Industrial unit identity layer.

Normalizes:
- enterprise name
- operational unit
- intelligence scope

OPERATIONAL
"""

import json
from datetime import datetime


def identity():

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "TCHE-20 Identity Layer V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "enterprise_unit":
            {
                "code":
                    "ТЧЭ-20",

                "type":
                    "LOCOMOTIVE_DEPOT",

                "intelligence_scope":
                    [
                        "FUEL",
                        "GSM",
                        "OPERATIONS",
                        "FINANCE",
                        "RISK",
                        "CAPITAL_DECISIONS"
                    ]
            },

        "message":
            "ENTERPRISE_UNIT_IDENTIFIED"

    }


if __name__ == "__main__":

    print(
        json.dumps(
            identity(),
            ensure_ascii=False,
            indent=2
        )
    )
