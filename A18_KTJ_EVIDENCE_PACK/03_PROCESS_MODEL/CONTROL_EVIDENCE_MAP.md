# A18 KTJ CONTROL EVIDENCE MAP v1.0

## Core Principle

Every management conclusion must be traceable.

SOURCE
→ EVENT
→ DOCUMENT
→ VALIDATION
→ RULE
→ DEVIATION
→ EVIDENCE
→ RISK
→ DECISION
→ ACTION
→ AUDIT

---

## CONTROL C-001 — Fuel Issue Traceability

Inputs:

- locomotive_id
- fuel_type
- quantity
- date_time
- location
- source_document

Expected:

Every fuel issue is traceable to a source event.

Status:

SHADOW MODEL

---

## CONTROL C-002 — Fuel Balance

Formula:

OPENING_BALANCE
+
RECEIPTS
-
ISSUES
-
ADJUSTMENTS
=
CLOSING_BALANCE

Status:

SHADOW MODEL

Requires:

Authoritative internal accounting process.

---

## CONTROL C-003 — Norm vs Fact

Formula:

DEVIATION =
ACTUAL_CONSUMPTION
-
NORMATIVE_CONSUMPTION

Status:

SHADOW MODEL

IMPORTANT:

Norm must come from an authoritative source.

A18 must not invent a KTZ norm.

---

## CONTROL C-004 — Document Completeness

Check:

OPERATION
→ REQUIRED DOCUMENT
→ DOCUMENT PRESENT
→ DOCUMENT VALID
→ DOCUMENT LINKED

Missing evidence:

DOCUMENTATION_GAP

Not automatically:

FRAUD

---

## CONTROL C-005 — Duplicate Event

Check:

Same:

OBJECT
+
TIME
+
OPERATION
+
SOURCE

appearing multiple times.

Classification:

DUPLICATE_CANDIDATE

---

## CONTROL C-006 — Historical Data Integrity

Historical records must not be silently rewritten.

Any correction requires:

OLD_RECORD
+
NEW_RECORD
+
REASON
+
ACTOR
+
TIMESTAMP

---

## CONTROL C-007 — Executive Escalation

Risk levels:

INFO
LOW
MEDIUM
HIGH
CRITICAL

Telegram is an escalation channel.

Telegram is NOT the system of record.

---

# PRINCIPLE

A18 does not accuse.

A18 detects.

A18 correlates.

A18 preserves evidence.

A18 escalates.

Human investigation makes the final determination.
