#!/usr/bin/env python3

import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

random.seed(18)

OUT = Path(__file__).parent / "synthetic_dataset_v1.json"

LOCOMOTIVES = [
    "TE33A-001",
    "TE33A-002",
    "TE33A-003",
    "TE33A-004",
    "TE33A-005",
]

ROUTES = [
    "KST-AST",
    "KST-ALA",
    "AST-KST",
    "ALA-KST",
]

FUEL_TYPES = [
    "DIESEL",
]

CASES = []

def uid(prefix):
    return prefix + "_" + uuid.uuid4().hex[:12]

def ts(i):
    base = datetime(2026, 1, 1, 8, 0, 0)
    return (
        base + timedelta(hours=i)
    ).isoformat()

def add_case(
    case_type,
    locomotive,
    route,
    fuel_issued,
    actual_consumption,
    normative_consumption,
    document_present=True,
    duplicate=False,
    telemetry_match=True,
):
    event_id = uid("EV")
    document_id = (
        uid("DOC")
        if document_present
        else None
    )

    CASES.append({
        "case_id": uid("CASE"),
        "data_origin": "SYNTHETIC",
        "case_type": case_type,
        "event": {
            "event_id": event_id,
            "locomotive_id": locomotive,
            "route": route,
            "timestamp": ts(len(CASES)),
            "operation": "TRIP",
        },
        "fuel": {
            "fuel_type": "DIESEL",
            "issued_liters": fuel_issued,
            "actual_consumption_liters": actual_consumption,
            "normative_consumption_liters": normative_consumption,
        },
        "document": {
            "document_id": document_id,
            "document_present": document_present,
            "document_type": "FUEL_OPERATION",
        },
        "telemetry": {
            "available": True,
            "consumption_liters": (
                actual_consumption
                if telemetry_match
                else actual_consumption + 250
            ),
        },
        "duplicate_candidate": duplicate,
    })

# ------------------------------------------------------------
# 500 NORMAL
# ------------------------------------------------------------

for i in range(500):
    norm = random.randint(900, 1500)

    add_case(
        "NORMAL",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

# ------------------------------------------------------------
# 100 OVERCONSUMPTION
# ------------------------------------------------------------

for i in range(100):
    norm = random.randint(900, 1500)
    actual = int(norm * random.uniform(1.15, 1.45))

    add_case(
        "OVERCONSUMPTION",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        actual,
        actual,
        norm,
    )

# ------------------------------------------------------------
# 100 FUEL SHORTAGE
# ------------------------------------------------------------

for i in range(100):
    norm = random.randint(900, 1500)
    issued = int(norm * random.uniform(0.50, 0.80))

    add_case(
        "FUEL_SHORTAGE",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        issued,
        issued,
        norm,
    )

# ------------------------------------------------------------
# 75 DUPLICATES
# ------------------------------------------------------------

for i in range(75):
    norm = random.randint(900, 1500)

    add_case(
        "DUPLICATE_EVENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        duplicate=True,
    )

# ------------------------------------------------------------
# 50 ORPHAN DOCUMENT / DOCUMENT WITHOUT EVENT
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    add_case(
        "ORPHAN_DOCUMENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

    CASES[-1]["event"]["event_id"] = None

# ------------------------------------------------------------
# 50 MISSING DOCUMENT
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    add_case(
        "MISSING_DOCUMENT",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        document_present=False,
    )

# ------------------------------------------------------------
# 50 BALANCE MISMATCH
# ------------------------------------------------------------

for i in range(50):
    norm = random.randint(900, 1500)

    case = add_case(
        "BALANCE_MISMATCH",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
    )

    CASES[-1]["fuel"]["balance_deviation_liters"] = random.randint(
        50,
        500,
    )

# ------------------------------------------------------------
# 25 TELEMETRY MISMATCH
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)

    add_case(
        "TELEMETRY_MISMATCH",
        random.choice(LOCOMOTIVES),
        random.choice(ROUTES),
        norm,
        norm,
        norm,
        telemetry_match=False,
    )

# ------------------------------------------------------------
# 25 REPEATED ANOMALIES
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)
    actual = int(norm * 1.30)

    case = add_case(
        "REPEATED_ANOMALY",
        "TE33A-001",
        "KST-AST",
        actual,
        actual,
        norm,
    )

    CASES[-1]["repeat_pattern"] = {
        "locomotive_id": "TE33A-001",
        "route": "KST-AST",
        "occurrences": 5,
    }

# ------------------------------------------------------------
# 25 COMBINED CRITICAL CASES
# ------------------------------------------------------------

for i in range(25):
    norm = random.randint(900, 1500)
    actual = int(norm * 1.50)

    case = add_case(
        "COMBINED_CRITICAL",
        "TE33A-002",
        "KST-ALA",
        actual,
        actual,
        norm,
        document_present=False,
        telemetry_match=False,
    )

    CASES[-1]["fuel"]["balance_deviation_liters"] = 700
    CASES[-1]["repeat_pattern"] = {
        "locomotive_id": "TE33A-002",
        "route": "KST-ALA",
        "occurrences": 8,
    }

# ------------------------------------------------------------
# FORCE EXACT 1000
# ------------------------------------------------------------

CASES = CASES[:1000]

payload = {
    "dataset": "A18_KTJ_SYNTHETIC_v1",
    "data_origin": "SYNTHETIC",
    "generated_at": datetime.now().isoformat(),
    "records": len(CASES),
    "cases": CASES,
}

OUT.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    ),
    encoding="utf-8",
)

print("SYNTHETIC_DATASET:", OUT)
print("RECORDS:", len(CASES))
print("DATA_ORIGIN: SYNTHETIC")
