# A18 KTJ SOURCE EVIDENCE MATRIX v1.2

## Purpose

This matrix separates:

1. Regulatory facts
2. Public KTZ evidence
3. Industry references
4. A18 design assumptions
5. Items requiring internal validation

A public source must never be interpreted as proof of an internal KTZ
process unless the source explicitly establishes that process.

---

## EVIDENCE LEVELS

### E1 — REGULATORY FACT

Directly established by an authoritative legal or regulatory source.

### E2 — OFFICIAL KTZ PUBLIC EVIDENCE

Published directly by KTZ or an authoritative government source
describing KTZ activity.

### E3 — PUBLIC INDUSTRY EVIDENCE

Industry practice, research or external benchmark.

### E4 — A18 CONTROL DESIGN

A proposed A18 control derived from available evidence.

### E5 — UNVERIFIED

Potentially relevant but requiring authoritative confirmation.

---

# EVIDENCE MATRIX

## E-001

Subject:

Railway technical operation.

Evidence:

Rules of Technical Operation of Railway Transport of the Republic
of Kazakhstan.

Evidence Level:

E1

Supports:

Regulatory context for technical operation of railway transport.

Does NOT establish:

Specific internal KTZ depot workflows.

A18 Use:

REGULATORY_CONTEXT

---

## E-002

Subject:

Fuel consumption recording devices.

Evidence:

The Rules of Technical Operation state that instruments and devices
installed on locomotives and multiple-unit rolling stock that register
electricity and fuel consumption are subject to sealing.

Evidence Level:

E1

Supports:

Control of integrity of fuel/electricity consumption recording
equipment.

Does NOT establish:

The exact KTZ IT architecture or telemetry platform.

A18 Use:

CONTROL_C01_SENSOR_INTEGRITY

---

## E-003

Subject:

Primary accounting documents.

Evidence:

The Kazakhstan Law on Accounting and Financial Reporting establishes
that accounting records are based on primary documents documenting
operations or events.

Evidence Level:

E1

Supports:

Evidence provenance and document traceability.

Does NOT establish:

Which internal KTZ forms are used.

A18 Use:

CONTROL_C02_PRIMARY_EVIDENCE

---

## E-004

Subject:

Document flow.

Evidence:

Accounting rules require an organization to maintain an approved list,
forms, procedures and periods for preparation and storage of primary
documents and accounting registers, considering business processes.

Evidence Level:

E1

Supports:

Document lifecycle and provenance controls.

Does NOT establish:

KTZ-specific document workflow.

A18 Use:

CONTROL_C03_DOCUMENT_LINEAGE

---

## E-005

Subject:

Document corrections.

Evidence:

Applicable accounting rules establish requirements for corrections
to primary documents and their confirmation by participants in the
operation.

Evidence Level:

E1

Supports:

Audit trail for corrections.

Does NOT establish:

KTZ-specific correction workflow.

A18 Use:

CONTROL_C04_CORRECTION_AUDIT

---

## E-006

Subject:

KTZ digitalization.

Evidence:

The Ministry of Transport publicly reported that KTZ representatives
presented digitalization initiatives in the railway industry, including
Trip Optimizer aimed at improving transportation efficiency and
saving fuel resources.

Evidence Level:

E2

Supports:

Public evidence that digital tools related to operational efficiency
and fuel economy exist in the railway context involving KTZ.

Does NOT establish:

Specific implementation at a particular depot.

A18 Use:

PUBLIC_CONTEXT_DIGITAL_FUEL_CONTROL

---

## E-007

Subject:

Fuel consumption norms.

Evidence:

No authoritative KTZ-specific fuel norm has yet been established
inside the A18 evidence pack.

Evidence Level:

E5

Status:

OPEN

A18 Rule:

Never invent a KTZ fuel norm.

---

## E-008

Subject:

Locomotive telemetry.

Evidence:

Public evidence indicates digitalization and operational optimization
initiatives, but the exact data fields and interfaces available to A18
have not been established.

Evidence Level:

E5

Status:

REQUIRES INTERNAL VALIDATION

---

## E-009

Subject:

Fuel issue documentation.

Evidence:

The requirement for primary documentation provides a regulatory basis
for evidence traceability, but the exact internal KTZ fuel issue form
has not been established.

Evidence Level:

E1 + E5

Status:

PARTIALLY SUPPORTED

---

## E-010

Subject:

Anomaly detection.

Evidence:

No regulation identified in the current research states that a specific
A18-style anomaly algorithm must be used.

Evidence Level:

E4

Status:

A18 DESIGN

Principle:

ANOMALY != VIOLATION

---

# FINAL EVIDENCE PRINCIPLE

A18 distinguishes:

FACT
from
INFERENCE
from
ASSUMPTION
from
CONTROL DESIGN.

No control may be presented as an official KTZ process without evidence.
