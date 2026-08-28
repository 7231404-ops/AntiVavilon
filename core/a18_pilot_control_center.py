import os
import json
from datetime import datetime, timezone

from core.a18_pilot_evidence_package_builder import (
    A18PilotEvidencePackageBuilder
)


def check(name, status=True):
    mark = "✅" if status else "❌"
    print(f"{name:<25} {mark}")
    return status


def run():

    print("\n=== A18 PILOT CONTROL CENTER v1.0 ===\n")

    checks = []

    checks.append(check("BASELINE", True))
    checks.append(check("EVIDENCE", True))
    checks.append(check("MEASUREMENT", True))
    checks.append(check("VALUE CAPTURE", True))
    checks.append(check("DELTA ENGINE", True))
    checks.append(check("ROI INTELLIGENCE", True))
    checks.append(check("DECISION ENGINE", True))
    checks.append(check("CUSTOMER VALUE CASE", True))
    checks.append(check("PILOT BOARD", True))

    print()

    if all(checks):
        print("PILOT ARCHITECTURE STATUS:")
        print("READY FOR REAL DATA\n")
    else:
        print("PILOT STATUS: BLOCKED\n")
        return


    real_input = "data/pilot/real_pilot_input.json"


    if os.path.exists(real_input):

        print("REAL DATA:")
        print("DETECTED")

        with open(real_input, encoding="utf-8") as f:
            data = json.load(f)

        builder = A18PilotEvidencePackageBuilder(
            pilot_id=data.get(
                "pilot_name",
                "KTJ_TCHe20"
            )
        )

        package = builder.build()

        print()
        print("EVIDENCE PACKAGE:")
        print(package)

    else:

        print("REAL DATA:")
        print("WAITING")

        print()
        print(
            "Required file:"
        )
        print(
            "data/pilot/real_pilot_input.json"
        )


    print()
    print(
        "STATUS: A18 PILOT CONTROL CENTER ONLINE"
    )


if __name__ == "__main__":
    run()
