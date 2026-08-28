# A18 KTJ FUEL CONTROL PROCESS v1.0

## Status

SHADOW CONTROL MODEL

## Important

This is not a confirmed KTZ internal process.

It is a proposed control architecture based on regulatory context,
accounting principles and operational logic.

---

## PROCESS

1. FUEL_RECEIPT

Fuel enters controlled inventory.

Evidence:

RECEIPT_DOCUMENT

↓

2. FUEL_STORAGE

Fuel is held in inventory.

Evidence:

STORAGE_BALANCE

↓

3. FUEL_ISSUE

Fuel is issued to locomotive or operational unit.

Evidence:

ISSUE_DOCUMENT

↓

4. LOCOMOTIVE_OPERATION

Locomotive performs operational activity.

Evidence:

TRIP_RECORD
OPERATIONAL_RECORD
TELEMETRY

↓

5. FUEL_CONSUMPTION

Actual fuel consumption is measured or calculated.

Evidence:

MEASUREMENT
CALCULATION
TELEMETRY

↓

6. NORM_COMPARISON

Actual consumption is compared with authoritative norm.

↓

7. DEVIATION

Deviation is calculated.

↓

8. EXPLANATION

Possible operational explanations are checked.

Examples:

- route conditions
- weather
- load
- idle time
- technical condition
- shunting
- operational delays

↓

9. EVIDENCE_REVIEW

Supporting documents are reviewed.

↓

10. RISK_CLASSIFICATION

INFO
LOW
MEDIUM
HIGH
CRITICAL

↓

11. HUMAN_REVIEW

Responsible person reviews the case.

↓

12. DECISION

ACCEPTED
EXPLAINED
CORRECTED
INVESTIGATE
ESCALATE

↓

13. AUDIT

All actions preserved.

---

## CONTROL PRINCIPLE

ANOMALY != VIOLATION

ANOMALY = SIGNAL FOR REVIEW

---

## PRODUCTION STATUS

NOT PRODUCTION VALIDATED
