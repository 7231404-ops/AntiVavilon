# A18 KTJ CONTROL MATRIX v1.0

## Core Principle

A18 does not accuse.

A18 detects.

A18 correlates.

A18 preserves evidence.

A18 escalates.

Human review makes the final determination.

---

# C01 — SENSOR / METER INTEGRITY

Purpose:

Detect potential integrity issues with fuel consumption recording
equipment.

Inputs:

- locomotive_id
- device_id
- seal_status
- seal_event
- maintenance_event
- telemetry_status

Logic:

Detect:

- missing seal status
- unexpected seal change
- device replacement without trace
- telemetry interruption

Risk:

MEDIUM / HIGH

Evidence Basis:

Regulatory requirement concerning sealing of fuel consumption
recording instruments.

Status:

REGULATORY-SUPPORTED CONTROL

---

# C02 — PRIMARY EVIDENCE TRACEABILITY

Purpose:

Ensure material operational events have traceable source evidence.

Inputs:

- event_id
- source_document_id
- document_type
- document_timestamp
- responsible_person

Logic:

EVENT
→ DOCUMENT
→ SOURCE

If missing:

DOCUMENTATION_GAP

Risk:

LOW / MEDIUM / HIGH

Status:

REGULATORY-SUPPORTED CONTROL

---

# C03 — DOCUMENT LINEAGE

Purpose:

Track the lifecycle of evidence.

States:

CREATED
RECEIVED
VALIDATED
ACCEPTED
CORRECTED
REJECTED
ARCHIVED

Every state transition should preserve:

- timestamp
- actor
- reason

Status:

A18 CONTROL DESIGN
REGULATORYALLY INFORMED

---

# C04 — CORRECTION AUDIT

Purpose:

Prevent silent modification of historical evidence.

Required:

OLD_VALUE
NEW_VALUE
ACTOR
TIMESTAMP
REASON

Rule:

Historical data is never silently overwritten.

Status:

REGULATORYALLY INFORMED

---

# C05 — FUEL BALANCE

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

Inputs:

- opening_balance
- receipts
- issues
- adjustments
- closing_balance

Output:

BALANCE_DEVIATION

Status:

A18 CONTROL DESIGN

Requires:

Internal validation of accounting workflow.

---

# C06 — NORM VS FACT

Formula:

DEVIATION_LITERS
=
ACTUAL_CONSUMPTION
-
NORMATIVE_CONSUMPTION

Formula:

DEVIATION_PERCENT
=
DEVIATION_LITERS
/
NORMATIVE_CONSUMPTION
× 100

Critical Rule:

NORMATIVE_CONSUMPTION must originate from an authoritative source.

If absent:

NORM_STATUS = UNKNOWN

Do not calculate a false normative conclusion.

Status:

A18 CONTROL DESIGN

---

# C07 — ROUTE / OPERATIONAL CONTEXT

Purpose:

Avoid simplistic fuel anomaly detection.

Context:

- route
- distance
- load
- weather
- idle_time
- shunting
- delays
- technical_condition

Status:

A18 CONTROL DESIGN

---

# C08 — DUPLICATE EVENT

Detect repeated records.

Key:

OBJECT
+
TIME
+
OPERATION
+
SOURCE

Output:

DUPLICATE_CANDIDATE

Status:

A18 CONTROL

---

# C09 — DOCUMENT WITHOUT EVENT

Detect documents with no corresponding operational event.

Output:

ORPHAN_DOCUMENT

Status:

A18 CONTROL

---

# C10 — EVENT WITHOUT DOCUMENT

Detect operational events lacking expected evidence.

Output:

MISSING_DOCUMENT

Status:

A18 CONTROL

---

# C11 — FUEL / TELEMETRY MISMATCH

Compare:

DOCUMENTED_FUEL
vs
TELEMETRY_INDICATOR

Output:

DATA_MISMATCH

Important:

Mismatch is a signal for investigation.

It is not proof of wrongdoing.

Status:

A18 CONTROL

Requires:

Verified telemetry access.

---

# C12 — REPEATED ANOMALY

Detect recurring deviation patterns involving:

- same locomotive
- same route
- same operator
- same depot
- same fuel station

Output:

PATTERN_CANDIDATE

Status:

A18 CONTROL

---

# C13 — UNEXPLAINED DEVIATION

Condition:

Deviation exceeds configured threshold
AND
no accepted operational explanation exists.

Output:

UNEXPLAINED_DEVIATION

Status:

A18 CONTROL

---

# C14 — RISK SCORE

Inputs:

- deviation magnitude
- recurrence
- evidence completeness
- data quality
- operational context
- historical pattern

Levels:

INFO
LOW
MEDIUM
HIGH
CRITICAL

Status:

A18 CONTROL

---

# C15 — HUMAN REVIEW

Every material anomaly enters human review.

Possible outcomes:

ACCEPTED
EXPLAINED
CORRECTED
INVESTIGATE
ESCALATE

Status:

MANDATORY CONTROL PRINCIPLE

---

# C16 — EXECUTIVE ESCALATION

Telegram is used only for escalation.

System of record:

AUTHORITATIVE DATABASE

Telegram:

NOT SYSTEM OF RECORD

Status:

A18 ARCHITECTURAL PRINCIPLE

---

# C17 — HISTORICAL IMMUTABILITY

Historical records cannot be silently rewritten.

Corrections require:

OLD_RECORD
+
NEW_RECORD
+
REASON
+
ACTOR
+
TIMESTAMP

Status:

A18 AUDIT CONTROL

---

# C18 — TELEGRAM MESSAGE IDENTITY

Every sent alert must have a unique message identity.

Required:

telegram_message_id
+
alert_id
+
send_timestamp

Duplicate message IDs:

BLOCK

Status:

IMPLEMENTED

---

# C19 — ALERT ID DEDUPLICATION

Repeated alert_id must be detected before a new journal entry.

Status:

IMPLEMENTED

---

# C20 — PRODUCTION SEND LOCK

Production Telegram sending requires explicit enablement.

Default:

BLOCKED

Nested locks:

BLOCKED

Recovery after exception:

REQUIRED

Status:

IMPLEMENTED / VERIFIED

---

# C21 — EVIDENCE COMPLETENESS

Each material anomaly must expose:

SOURCE
→ EVENT
→ DOCUMENT
→ RULE
→ DEVIATION
→ EVIDENCE
→ DECISION

Output:

EVIDENCE_COMPLETE
or
EVIDENCE_GAP

Status:

A18 CONTROL

---

# C22 — DATA LINEAGE

Every analytical result must identify:

SOURCE_SYSTEM
SOURCE_RECORD_ID
INGESTION_TIME
TRANSFORMATION
ANALYSIS_VERSION

Status:

A18 CONTROL

---

# C23 — ANOMALY ≠ VIOLATION

The system must not automatically classify an anomaly as misconduct.

Required sequence:

ANOMALY
→ REVIEW
→ EVIDENCE
→ HUMAN DECISION

Status:

MANDATORY A18 PRINCIPLE

---

# C24 — AUDIT TRAIL

Every control decision must preserve:

CONTROL_ID
CASE_ID
INPUTS
RULE_VERSION
RESULT
ACTOR
TIMESTAMP
DECISION

Status:

A18 CONTROL

---

# C25 — PRODUCTION READINESS GATE

Production deployment requires:

1. Internal process validation
2. Data lineage validation
3. Normative source validation
4. Security review
5. Audit review
6. Synthetic regression
7. Shadow-mode validation
8. Human acceptance

Status:

NOT PASSED

---

# FINAL MODEL

SOURCE
→ VALIDATION
→ CORRELATION
→ NORM
→ FACT
→ DEVIATION
→ EVIDENCE
→ RISK
→ HUMAN REVIEW
→ DECISION
→ ACTION
→ AUDIT
