# A18 KTJ CONTROL MATRIX v1.5

| Control | Control Name | Purpose |
|---|---|---|
| C02 | Missing Document | Detect expected document absence |
| C05 | Fuel Balance | Detect fuel balance deviation |
| C06 | Norm vs Fact | Compare normative and actual consumption |
| C08 | Duplicate Event | Detect duplicated operational event |
| C09 | Orphan Document | Detect document without valid event linkage |
| C10 | Missing Document | Detect secondary documentation gap |
| C11 | Telemetry Mismatch | Detect conflict between telemetry and operational data |
| C12 | Repeated Anomaly | Detect repeated abnormal pattern |
| C13 | Overconsumption | Detect excessive fuel consumption |
| C26 | Fuel Shortage Candidate | Detect fuel issued below normative consumption |

---

## C26 INTERPRETATION

C26 is a detection signal.

It does not equal:

- theft;
- fraud;
- violation;
- employee misconduct.

C26 requires human review and contextual verification.

---

## CONTROL PRINCIPLE

Every control should produce:

1. Control ID
2. Classification
3. Severity
4. Evidence reference
5. Human review requirement
6. Decision state

---

## TRACEABILITY

Source

→ Event

→ Document

→ Control

→ Finding

→ Risk

→ Human Review

→ Decision
