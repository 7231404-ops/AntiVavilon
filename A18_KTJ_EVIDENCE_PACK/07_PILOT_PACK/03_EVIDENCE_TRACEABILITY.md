# A18 KTJ EVIDENCE TRACEABILITY MODEL

## OBJECTIVE

Every detected control condition must remain traceable to its source.

---

## TRACEABILITY CHAIN

SOURCE

↓

EVENT

↓

DOCUMENT

↓

CONTROL

↓

FINDING

↓

RISK

↓

HUMAN REVIEW

↓

DECISION

---

## REQUIRED EVIDENCE

Each result should retain:

- source;
- event_id;
- document_id;
- control_results;
- findings;
- severity;
- classification;
- human_review_required;
- decision.

---

## PRINCIPLE

A detection without evidence is not an operational decision.

A18 KTJ separates:

**Detection**

from

**Interpretation**

from

**Decision**

This prevents automatic conversion of an anomaly signal
into an unsupported accusation or operational action.

---

## AUDITABILITY

The pilot must preserve:

- original input;
- control execution result;
- generated finding;
- evidence chain;
- reviewer decision;
- final disposition.

No evidence should be silently overwritten.
