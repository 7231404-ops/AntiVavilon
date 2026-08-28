# A18 KTJ FORENSIC & CONTROL FRAMEWORK
# LIMITATIONS

## Purpose

This document defines the known limitations of the A18 KTJ Shadow
Control Model.

## 1. Internal KTZ Documentation

The project currently does not possess a complete authoritative set
of internal KTZ operational documents for a specific depot.

Unknowns may include:

- internal fuel accounting procedures
- internal dispatch procedures
- official document forms
- internal approval chains
- depot-specific fuel norms
- locomotive-specific operational norms
- internal ERP integrations
- internal data exchange formats
- official responsibility matrices
- internal investigation procedures

## 2. Public Data Limitation

Publicly available information cannot be treated as a complete
representation of internal KTZ processes.

Public sources are used only as evidence for:

- regulatory context
- general industry logic
- publicly documented requirements
- external best practices

## 3. Synthetic Data

Synthetic data is not operational evidence.

Synthetic scenarios are used only to validate:

- detection logic
- anomaly classification
- data consistency
- deduplication
- risk scoring
- reporting

## 4. Shadow Mode

The A18 KTJ Shadow Control Model does not claim:

"this is how KTZ operates."

It claims:

"this is how A18 would control and analyse the process based on
available evidence and explicit assumptions."

## 5. Regulatory Interpretation

Regulatory documents must be interpreted carefully.

A18 does not replace:

- legal review
- accounting review
- technical review
- railway safety review
- internal compliance procedures

## 6. Production Data

No production KTZ data should be inserted into the model unless:

- its source is known
- its provenance is recorded
- its legal use is permitted
- its integrity can be verified

## 7. Telegram Alert Layer

The Telegram layer is an escalation mechanism.

It is not the system of record.

The system of record must remain the authoritative database or
document repository.

## 8. Historical Message ID Collision

Telegram Message ID 5659 currently exists against two distinct
historical alert IDs.

This collision must not be silently repaired by deleting or rewriting
history.

The historical records are preserved.

A future reconciliation process must establish the correct lineage
without destroying audit evidence.

## 9. Production Readiness

The system is NOT production-ready for live Telegram sending.

Production send remains explicitly blocked.

