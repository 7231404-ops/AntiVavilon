# A18 KTJ REGULATORY MATRIX v1.0

## Purpose

This matrix connects publicly available regulatory requirements
with the A18 KTJ Shadow Control Model.

IMPORTANT:

This document does NOT claim to represent internal KTZ procedures.

Each control is classified as:

- VERIFIED
- PUBLIC-SOURCE DERIVED
- SHADOW ASSUMPTION
- REQUIRES INTERNAL VALIDATION

---

## REG-001 — Railway Technical Operation

Source:

Rules of Technical Operation of Railway Transport of the Republic
of Kazakhstan.

Authority:

Republic of Kazakhstan / authorized transport authority.

Status:

VERIFIED

A18 Relevance:

Provides the regulatory context for technical operation of railway
transport and locomotive operation.

A18 Control Implication:

Operational events should be connected to identifiable railway
objects and operational records.

Does NOT Prove:

Specific internal KTZ workflows.

Requires:

Depot-specific process documentation.

---

## REG-002 — Rolling Stock Technical Operation

Source:

Rules of Technical Operation, Maintenance and Repair of Rolling Stock.

Status:

VERIFIED

A18 Relevance:

Technical operation includes compliance with operational
documentation and requirements related to safe operation.

A18 Control Implication:

The system should preserve links between:

OBJECT
→ OPERATION
→ DOCUMENT
→ TECHNICAL EVENT
→ CONTROL RESULT

Does NOT Prove:

The exact internal KTZ document flow.

---

## REG-003 — Primary Accounting Documents

Source:

Law of the Republic of Kazakhstan
"On Accounting and Financial Reporting".

Status:

VERIFIED

A18 Relevance:

Accounting records are based on primary documents that document
the fact of an operation or event.

A18 Control Implication:

Every material A18 control event should maintain an evidence link
to its source document or source data.

Minimum conceptual chain:

SOURCE EVENT
→ PRIMARY EVIDENCE
→ REGISTER
→ ANALYSIS
→ DECISION

Does NOT Prove:

Which exact forms KTZ uses internally.

---

## REG-004 — Document Flow

Source:

Rules of Accounting in the Republic of Kazakhstan.

Status:

VERIFIED

A18 Relevance:

The movement of primary documents is subject to an approved
document flow process.

A18 Control Implication:

A18 should track document provenance and status.

Recommended statuses:

CREATED
RECEIVED
VALIDATED
ACCEPTED
REJECTED
CORRECTED
ARCHIVED

Does NOT Prove:

KTZ-specific document workflow.

---

## REG-005 — Fuel Consumption

Status:

REQUIRES INTERNAL VALIDATION

A18 Position:

Fuel consumption control requires a normative reference.

Possible sources:

- official regulatory norms
- locomotive technical documentation
- approved enterprise norms
- route-specific norms
- seasonal corrections
- operational corrections

A18 MUST NOT invent a KTZ fuel norm.

Until verified:

FUEL_NORM_STATUS = UNKNOWN

---

## REG-006 — Fuel Issue

Status:

REQUIRES INTERNAL VALIDATION

Required evidence:

- fuel issue document
- date/time
- location
- locomotive
- fuel type
- quantity
- responsible person
- source system

A18 Control:

Issue event must be traceable.

---

## REG-007 — Fuel Write-Off

Status:

REQUIRES INTERNAL VALIDATION

Required evidence:

- operational basis
- consumption calculation
- applicable norm
- actual consumption
- approval
- supporting documents

A18 Control:

Write-off without traceable evidence should be classified as:

DOCUMENTATION_GAP

not automatically as fraud.

---

## REG-008 — Safety and Operational Context

Source:

Railway safety regulations of the Republic of Kazakhstan.

Status:

VERIFIED

A18 Relevance:

Operational controls must not interfere with safety-critical
railway operations.

A18 Principle:

CONTROL_SYSTEM != SAFETY_CRITICAL_COMMAND_SYSTEM

A18 is an analytical and escalation layer.

---

# CONCLUSION

The regulatory evidence supports building an evidence-based control
architecture.

It does NOT yet establish the exact internal KTZ process.

Therefore the current A18 model remains:

SHADOW CONTROL MODEL

Production deployment requires internal validation.
