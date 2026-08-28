import json
from datetime import datetime, timezone
from pathlib import Path


INPUT = Path("data/real_pilot_input.json")
OUTPUT = Path("reports/executive/A18_ROI_CONFIRMED_REPORT_v1.0.json")


def calculate_roi():

    if not INPUT.exists():
        raise FileNotFoundError(
            "Missing data/real_pilot_input.json"
        )

    with open(INPUT, "r", encoding="utf-8") as f:
        data = json.load(f)

    investment = data["economic"]["investment"]
    saved_cost = data["economic"]["saved_cost"]

    if investment <= 0:
        roi_status = "WAITING_VALID_INVESTMENT"
        roi_percent = None
    else:
        roi_percent = round(
            ((saved_cost - investment) / investment) * 100,
            2
        )
        roi_status = "CALCULATED"

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "system": "A18.SYSTEMS",
        "layer": "ROI Confirmation Engine",
        "pilot": data.get("pilot_name"),

        "economic": {
            "investment": investment,
            "saved_cost": saved_cost,
            "roi_percent": roi_percent
        },

        "status": roi_status,

        "decision": {
            "next_stage":
                "CUSTOMER_VERIFICATION"
                if roi_status == "CALCULATED"
                else "WAITING_REAL_VALUES"
        }
    }

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            report,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    ))

    print()
    print("REPORT:", OUTPUT)


if __name__ == "__main__":
    print("=== A18 ROI CONFIRMATION ENGINE v1.0 ===")
    calculate_roi()
